"""
Evidence Collection Agent
Gathers compliance evidence from source systems
"""

import uuid
from datetime import datetime
from typing import List, Dict, Optional
import requests
from control_schema import (
    EvidenceItem, EvidenceType, SourceSystem, Control
)


class GitHubCollector:
    """Collects evidence from GitHub"""
    
    def __init__(self, token: str, org: str):
        self.token = token
        self.org = org
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self.source = SourceSystem(
            system_name="GitHub",
            system_type="VCS",
            connection_params={"org": org}
        )
    
    def collect_user_list(self) -> EvidenceItem:
        """Collect organization members"""
        url = f"{self.base_url}/orgs/{self.org}/members"
        
        all_members = []
        page = 1
        
        while True:
            response = requests.get(
                url,
                headers=self.headers,
                params={"page": page, "per_page": 100}
            )
            response.raise_for_status()
            
            members = response.json()
            if not members:
                break
                
            all_members.extend(members)
            page += 1
        
        # Enrich with user details
        enriched_members = []
        for member in all_members:
            user_url = member["url"]
            user_response = requests.get(user_url, headers=self.headers)
            user_response.raise_for_status()
            user_data = user_response.json()
            
            enriched_members.append({
                "user_id": user_data["id"],
                "username": user_data["login"],
                "email": user_data.get("email"),
                "name": user_data.get("name"),
                "role": member.get("role", "member"),
                "created_at": user_data["created_at"],
                "two_factor_enabled": user_data.get("two_factor_authentication", False)
            })
        
        return EvidenceItem(
            evidence_id=str(uuid.uuid4()),
            evidence_type=EvidenceType.USER_LIST,
            source_system="GitHub",
            collected_at=datetime.now(),
            raw_data={
                "members": enriched_members,
                "total_count": len(enriched_members)
            },
            metadata={
                "org": self.org,
                "collection_method": "github_api"
            }
        )
    
    def collect_mfa_status(self) -> EvidenceItem:
        """Collect MFA status for organization members"""
        user_evidence = self.collect_user_list()
        
        mfa_data = []
        for member in user_evidence.raw_data["members"]:
            mfa_data.append({
                "user_id": member["user_id"],
                "username": member["username"],
                "mfa_enabled": member["two_factor_enabled"]
            })
        
        return EvidenceItem(
            evidence_id=str(uuid.uuid4()),
            evidence_type=EvidenceType.MFA_STATUS,
            source_system="GitHub",
            collected_at=datetime.now(),
            raw_data={
                "mfa_status": mfa_data,
                "total_users": len(mfa_data),
                "mfa_enabled_count": sum(1 for u in mfa_data if u["mfa_enabled"])
            },
            metadata={
                "org": self.org,
                "collection_method": "github_api"
            }
        )
    
    def collect_repository_permissions(self, max_repos: int = 10) -> EvidenceItem:
        """Collect repository access and branch protection settings"""
        url = f"{self.base_url}/orgs/{self.org}/repos"
        
        response = requests.get(
            url,
            headers=self.headers,
            params={"per_page": max_repos, "sort": "updated"}
        )
        response.raise_for_status()
        repos = response.json()
        
        repo_configs = []
        for repo in repos[:max_repos]:
            repo_name = repo["name"]
            default_branch = repo["default_branch"]
            
            # Get branch protection
            protection_url = f"{self.base_url}/repos/{self.org}/{repo_name}/branches/{default_branch}/protection"
            protection_response = requests.get(protection_url, headers=self.headers)
            
            protection_data = None
            if protection_response.status_code == 200:
                protection = protection_response.json()
                protection_data = {
                    "required_pull_request_reviews": protection.get("required_pull_request_reviews") is not None,
                    "required_approving_review_count": protection.get("required_pull_request_reviews", {}).get("required_approving_review_count", 0),
                    "enforce_admins": protection.get("enforce_admins", {}).get("enabled", False),
                    "restrictions": protection.get("restrictions") is not None,
                    "required_status_checks": protection.get("required_status_checks") is not None
                }
            
            repo_configs.append({
                "repository": f"{self.org}/{repo_name}",
                "default_branch": default_branch,
                "private": repo["private"],
                "protection_enabled": protection_data is not None,
                "protection_rules": protection_data,
                "updated_at": repo["updated_at"]
            })
        
        return EvidenceItem(
            evidence_id=str(uuid.uuid4()),
            evidence_type=EvidenceType.PERMISSION_CONFIG,
            source_system="GitHub",
            collected_at=datetime.now(),
            raw_data={
                "repositories": repo_configs,
                "total_analyzed": len(repo_configs)
            },
            metadata={
                "org": self.org,
                "collection_method": "github_api"
            }
        )
    
    def collect_access_logs(self, days: int = 30) -> EvidenceItem:
        """Collect audit log events (requires GitHub Enterprise)"""
        # Note: This endpoint requires GitHub Enterprise
        # For MVP, we'll use a simplified version
        url = f"{self.base_url}/orgs/{self.org}/audit-log"
        
        response = requests.get(
            url,
            headers=self.headers,
            params={"per_page": 100}
        )
        
        logs = []
        if response.status_code == 200:
            logs = response.json()
        else:
            # Fallback: collect activity from organization events
            events_url = f"{self.base_url}/orgs/{self.org}/events"
            events_response = requests.get(events_url, headers=self.headers)
            if events_response.status_code == 200:
                events = events_response.json()
                logs = [
                    {
                        "timestamp": event["created_at"],
                        "user_id": event["actor"]["id"],
                        "username": event["actor"]["login"],
                        "event_type": event["type"],
                        "result": "success"
                    }
                    for event in events
                ]
        
        return EvidenceItem(
            evidence_id=str(uuid.uuid4()),
            evidence_type=EvidenceType.ACCESS_LOG,
            source_system="GitHub",
            collected_at=datetime.now(),
            raw_data={
                "logs": logs,
                "total_events": len(logs)
            },
            metadata={
                "org": self.org,
                "collection_method": "github_api",
                "note": "Using organization events as audit log proxy"
            }
        )


class EvidenceCollectionAgent:
    """Main agent for collecting all required evidence"""
    
    def __init__(self):
        self.collectors = {}
        self.execution_log = []
    
    def register_collector(self, name: str, collector):
        """Register a collector for a source system"""
        self.collectors[name] = collector
        self._log(f"Registered collector: {name}")
    
    def collect_for_control(self, control: Control) -> List[EvidenceItem]:
        """Collect all evidence required for a control"""
        self._log(f"Starting evidence collection for control {control.control_id}")
        
        evidence_items = []
        required_types = control.get_required_evidence_types()
        
        for evidence_type in required_types:
            self._log(f"Collecting evidence type: {evidence_type.value}")
            
            try:
                evidence = self._collect_by_type(evidence_type)
                if evidence:
                    evidence_items.append(evidence)
                    self._log(f"Successfully collected {evidence_type.value}: {evidence.evidence_id}")
                else:
                    self._log(f"No evidence collected for {evidence_type.value}")
            except Exception as e:
                self._log(f"Error collecting {evidence_type.value}: {str(e)}")
        
        self._log(f"Collection complete. Total items: {len(evidence_items)}")
        return evidence_items
    
    def _collect_by_type(self, evidence_type: EvidenceType) -> Optional[EvidenceItem]:
        """Route collection to appropriate collector"""
        # Use GitHub collector for all types in MVP
        github = self.collectors.get("github")
        if not github:
            return None
        
        if evidence_type == EvidenceType.USER_LIST:
            return github.collect_user_list()
        elif evidence_type == EvidenceType.MFA_STATUS:
            return github.collect_mfa_status()
        elif evidence_type == EvidenceType.PERMISSION_CONFIG:
            return github.collect_repository_permissions()
        elif evidence_type == EvidenceType.ACCESS_LOG:
            return github.collect_access_logs()
        elif evidence_type == EvidenceType.REVIEW_LOG:
            # Manual evidence - not automated in MVP
            return None
        
        return None
    
    def _log(self, message: str):
        """Add entry to execution log"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "message": message
        }
        self.execution_log.append(entry)
        print(f"[COLLECTOR] {message}")
    
    def get_execution_log(self) -> List[Dict]:
        """Return full execution log"""
        return self.execution_log.copy()
