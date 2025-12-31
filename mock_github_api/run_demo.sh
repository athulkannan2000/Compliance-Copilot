#!/bin/bash

# Demo Runner - Starts mock API and runs demo

echo "============================================================"
echo "COMPLIANCE COPILOT - ENHANCED DEMO"
echo "============================================================"
echo ""
echo "This demo will:"
echo "  1. Start mock GitHub API server (port 9000)"
echo "  2. Run audits for 5 sample companies"
echo "  3. Generate compliance reports"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Check if already running
if lsof -Pi :9000 -sTCP:LISTEN -t >/dev/null ; then
    echo "⚠️  Mock API already running on port 9000"
    echo ""
else
    echo "Starting mock GitHub API server..."
    python3 server.py &
    API_PID=$!
    
    # Wait for server to be ready
    sleep 2
    
    # Check if server started
    if ! lsof -Pi :9000 -sTCP:LISTEN -t >/dev/null ; then
        echo "❌ Failed to start mock API server"
        exit 1
    fi
    
    echo "✓ Mock API running (PID: $API_PID)"
    echo ""
fi

# Run demo
sleep 1
echo "Running enhanced demo..."
echo ""
python3 enhanced_demo.py

# Cleanup
if [ ! -z "$API_PID" ]; then
    echo ""
    echo "Stopping mock API server..."
    kill $API_PID 2>/dev/null
fi

echo ""
echo "✓ Demo complete!"
echo ""
echo "Review reports in: ./audit_reports/"
echo ""
