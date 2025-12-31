"""
Mock GitHub API Server
Simulates GitHub API for realistic demo without requiring real credentials
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from datetime import datetime, timedelta
import random


# Sample Companies Data
COMPANIES = {
    "techcorp": {
        "name": "TechCorp SaaS",
        "description": "B2B analytics platform",
        "employee_count": 45,
        "founded": "2022",
        "members": [
            {"id": 1001, "login": "alice_chen", "name": "Alice Chen", "email": "alice@techcorp.io", "role": "admin", "mfa": True},
            {"id": 1002, "login": "bob_wilson", "name": "Bob Wilson", "email": "bob@techcorp.io", "role": "member", "mfa": True},
            {"id": 1003, "login": "carol_martinez", "name": "Carol Martinez", "email": "carol@techcorp.io", "role": "member", "mfa": True},
            {"id": 1004, "login": "david_kim", "name": "David Kim", "email": "david@techcorp.io", "role": "member", "mfa": True},
            {"id": 1005, "login": "eve_johnson", "name": "Eve Johnson", "email": "eve@techcorp.io", "role": "member", "mfa": False},
        ],
        "repos": [
            {
                "name": "api-server",
                "private": True,
                "default_branch": "main",
                "protection": {
                    "enabled": True,
                    "required_reviews": 2,
                    "enforce_admins": True,
                    "required_status_checks": True
                }
            },
            {
                "name": "web-frontend",
                "private": True,
                "default_branch": "main",
                "protection": {
                    "enabled": True,
                    "required_reviews": 1,
                    "enforce_admins": False,
                    "required_status_checks": True
                }
            },
            {
                "name": "mobile-app",
                "private": True,
                "default_branch": "main",
                "protection": {
                    "enabled": False,
                    "required_reviews": 0,
                    "enforce_admins": False,
                    "required_status_checks": False
                }
            }
        ]
    },
    "fintech-labs": {
        "name": "FinTech Labs",
        "description": "Payment processing startup",
        "employee_count": 32,
        "founded": "2023",
        "members": [
            {"id": 2001, "login": "sarah_admin", "name": "Sarah Johnson", "email": "sarah@fintechlabs.co", "role": "admin", "mfa": True},
            {"id": 2002, "login": "mike_security", "name": "Mike Chang", "email": "mike@fintechlabs.co", "role": "admin", "mfa": True},
            {"id": 2003, "login": "jen_dev", "name": "Jennifer Lee", "email": "jen@fintechlabs.co", "role": "member", "mfa": True},
            {"id": 2004, "login": "tom_backend", "name": "Tom Anderson", "email": "tom@fintechlabs.co", "role": "member", "mfa": True},
            {"id": 2005, "login": "lisa_frontend", "name": "Lisa Brown", "email": "lisa@fintechlabs.co", "role": "member", "mfa": True},
            {"id": 2006, "login": "alex_devops", "name": "Alex Rivera", "email": "alex@fintechlabs.co", "role": "member", "mfa": True},
        ],
        "repos": [
            {
                "name": "payment-gateway",
                "private": True,
                "default_branch": "main",
                "protection": {
                    "enabled": True,
                    "required_reviews": 2,
                    "enforce_admins": True,
                    "required_status_checks": True
                }
            },
            {
                "name": "compliance-service",
                "private": True,
                "default_branch": "main",
                "protection": {
                    "enabled": True,
                    "required_reviews": 2,
                    "enforce_admins": True,
                    "required_status_checks": True
                }
            }
        ]
    },
    "healthtech-io": {
        "name": "HealthTech.io",
        "description": "HIPAA-compliant telehealth platform",
        "employee_count": 28,
        "founded": "2021",
        "members": [
            {"id": 3001, "login": "dr_smith", "name": "Dr. Emily Smith", "email": "emily@healthtech.io", "role": "admin", "mfa": True},
            {"id": 3002, "login": "john_cto", "name": "John Carter", "email": "john@healthtech.io", "role": "admin", "mfa": True},
            {"id": 3003, "login": "maria_dev", "name": "Maria Garcia", "email": "maria@healthtech.io", "role": "member", "mfa": True},
            {"id": 3004, "login": "kevin_qa", "name": "Kevin Patel", "email": "kevin@healthtech.io", "role": "member", "mfa": True},
            {"id": 3005, "login": "contractor_ext", "name": "External Contractor", "email": "external@contractor.com", "role": "member", "mfa": False},
        ],
        "repos": [
            {
                "name": "patient-portal",
                "private": True,
                "default_branch": "main",
                "protection": {
                    "enabled": True,
                    "required_reviews": 2,
                    "enforce_admins": True,
                    "required_status_checks": True
                }
            },
            {
                "name": "hipaa-logging",
                "private": True,
                "default_branch": "main",
                "protection": {
                    "enabled": True,
                    "required_reviews": 1,
                    "enforce_admins": True,
                    "required_status_checks": True
                }
            }
        ]
    },
    "eduplatform": {
        "name": "EduPlatform",
        "description": "Online learning management system",
        "employee_count": 18,
        "founded": "2024",
        "members": [
            {"id": 4001, "login": "founder_jane", "name": "Jane Doe", "email": "jane@eduplatform.com", "role": "admin", "mfa": True},
            {"id": 4002, "login": "dev_chris", "name": "Chris Taylor", "email": "chris@eduplatform.com", "role": "member", "mfa": True},
            {"id": 4003, "login": "intern_temp", "name": "Temp Intern", "email": "intern@eduplatform.com", "role": "member", "mfa": False},
            {"id": 4004, "login": "admin", "name": "Admin User", "email": "admin@eduplatform.com", "role": "admin", "mfa": True},
        ],
        "repos": [
            {
                "name": "lms-backend",
                "private": True,
                "default_branch": "master",
                "protection": {
                    "enabled": False,
                    "required_reviews": 0,
                    "enforce_admins": False,
                    "required_status_checks": False
                }
            },
            {
                "name": "student-frontend",
                "private": False,
                "default_branch": "main",
                "protection": {
                    "enabled": True,
                    "required_reviews": 1,
                    "enforce_admins": False,
                    "required_status_checks": False
                }
            }
        ]
    },
    "cloudops-pro": {
        "name": "CloudOps Pro",
        "description": "DevOps automation platform",
        "employee_count": 55,
        "founded": "2020",
        "members": [
            {"id": 5001, "login": "ceo_amanda", "name": "Amanda White", "email": "amanda@cloudops.pro", "role": "admin", "mfa": True},
            {"id": 5002, "login": "cto_michael", "name": "Michael Zhang", "email": "michael@cloudops.pro", "role": "admin", "mfa": True},
            {"id": 5003, "login": "eng_sarah", "name": "Sarah Lee", "email": "sarah@cloudops.pro", "role": "member", "mfa": True},
            {"id": 5004, "login": "eng_raj", "name": "Raj Kumar", "email": "raj@cloudops.pro", "role": "member", "mfa": True},
            {"id": 5005, "login": "eng_olivia", "name": "Olivia Moore", "email": "olivia@cloudops.pro", "role": "member", "mfa": True},
            {"id": 5006, "login": "shared_deploy", "name": "Shared Deploy", "email": "deploy@cloudops.pro", "role": "member", "mfa": False},
        ],
        "repos": [
            {
                "name": "orchestrator",
                "private": True,
                "default_branch": "main",
                "protection": {
                    "enabled": True,
                    "required_reviews": 2,
                    "enforce_admins": True,
                    "required_status_checks": True
                }
            },
            {
                "name": "cli-tool",
                "private": False,
                "default_branch": "main",
                "protection": {
                    "enabled": True,
                    "required_reviews": 1,
                    "enforce_admins": False,
                    "required_status_checks": True
                }
            },
            {
                "name": "internal-scripts",
                "private": True,
                "default_branch": "master",
                "protection": {
                    "enabled": False,
                    "required_reviews": 0,
                    "enforce_admins": False,
                    "required_status_checks": False
                }
            }
        ]
    }
}


class MockGitHubHandler(BaseHTTPRequestHandler):
    
    def log_message(self, format, *args):
        """Suppress default logging"""
        pass
    
    def _set_headers(self, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
    
    def _get_org_from_path(self):
        """Extract org name from URL path"""
        parts = self.path.split('/')
        # Check for /orgs/{org} pattern
        if 'orgs' in parts:
            idx = parts.index('orgs')
            if idx + 1 < len(parts):
                return parts[idx + 1].split('?')[0]
        # Check for /repos/{org} pattern
        if 'repos' in parts:
            idx = parts.index('repos')
            if idx + 1 < len(parts):
                return parts[idx + 1].split('?')[0]
        return None
    
    def do_GET(self):
        # User detail endpoint - handle first as it's org-independent
        if '/users/' in self.path:
            username = self.path.split('/users/')[1].split('?')[0]
            # Find member across all companies
            member = None
            for comp_data in COMPANIES.values():
                member = next((m for m in comp_data["members"] if m["login"] == username), None)
                if member:
                    break
            if member:
                self._set_headers()
                user_data = {
                    "id": member["id"],
                    "login": member["login"],
                    "name": member["name"],
                    "email": member["email"],
                    "created_at": (datetime.now() - timedelta(days=random.randint(30, 730))).isoformat() + "Z",
                    "two_factor_authentication": member["mfa"]
                }
                self.wfile.write(json.dumps(user_data).encode())
            else:
                self._set_headers(404)
                self.wfile.write(json.dumps({"error": "User not found"}).encode())
            return
        
        # All other endpoints require org context
        org_name = self._get_org_from_path()
        
        if not org_name or org_name not in COMPANIES:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Organization not found"}).encode())
            return
        
        company = COMPANIES[org_name]
        
        # Members endpoint
        if '/members' in self.path and '/members/' not in self.path:
            self._set_headers()
            members = [
                {
                    "id": m["id"],
                    "login": m["login"],
                    "url": f"http://localhost:9000/users/{m['login']}",
                    "role": m["role"]
                }
                for m in company["members"]
            ]
            self.wfile.write(json.dumps(members).encode())
            return
        
        # Repositories endpoint
        if '/repos' in self.path and 'branches' not in self.path:
            self._set_headers()
            repos = [
                {
                    "name": r["name"],
                    "private": r["private"],
                    "default_branch": r["default_branch"],
                    "updated_at": (datetime.now() - timedelta(days=random.randint(1, 30))).isoformat() + "Z"
                }
                for r in company["repos"]
            ]
            self.wfile.write(json.dumps(repos).encode())
            return
        
        # Branch protection endpoint
        if '/branches/' in self.path and '/protection' in self.path:
            path_parts = self.path.split('/')
            repo_idx = path_parts.index('repos') + 2
            repo_name = path_parts[repo_idx]
            
            repo = next((r for r in company["repos"] if r["name"] == repo_name), None)
            
            if repo and repo["protection"]["enabled"]:
                self._set_headers()
                protection = {
                    "required_pull_request_reviews": {
                        "required_approving_review_count": repo["protection"]["required_reviews"]
                    } if repo["protection"]["required_reviews"] > 0 else None,
                    "enforce_admins": {
                        "enabled": repo["protection"]["enforce_admins"]
                    },
                    "required_status_checks": {
                        "strict": True,
                        "contexts": ["ci/tests", "ci/lint"]
                    } if repo["protection"]["required_status_checks"] else None,
                    "restrictions": None
                }
                self.wfile.write(json.dumps(protection).encode())
            else:
                self._set_headers(404)
                self.wfile.write(json.dumps({"message": "Branch not protected"}).encode())
            return
        
        # Events endpoint (audit logs proxy)
        if '/events' in self.path:
            self._set_headers()
            events = []
            for i in range(20):
                member = random.choice(company["members"])
                event_types = ["PushEvent", "PullRequestEvent", "IssuesEvent", "CreateEvent"]
                events.append({
                    "id": str(6000 + i),
                    "type": random.choice(event_types),
                    "actor": {
                        "id": member["id"],
                        "login": member["login"]
                    },
                    "created_at": (datetime.now() - timedelta(hours=random.randint(1, 168))).isoformat() + "Z"
                })
            self.wfile.write(json.dumps(events).encode())
            return
        
        # Default: Not found
        self._set_headers(404)
        self.wfile.write(json.dumps({"error": "Endpoint not found"}).encode())


def run_server(port=9000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, MockGitHubHandler)
    print(f"\n{'='*60}")
    print(f"Mock GitHub API Server Running on http://localhost:{port}")
    print(f"{'='*60}\n")
    print("Available Organizations:")
    for org_name, company in COMPANIES.items():
        print(f"  - {org_name}: {company['name']} ({company['employee_count']} employees)")
        print(f"    Members: {len(company['members'])}, Repos: {len(company['repos'])}")
    print(f"\n{'='*60}\n")
    print("Press Ctrl+C to stop\n")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\nShutting down server...")
        httpd.shutdown()


if __name__ == '__main__':
    run_server()
