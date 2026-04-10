#!/usr/bin/env python3
"""
Test script for the Legal Contract Risk Analysis System
"""

import sys
import os

# Add backend to path
sys.path.append('backend')

from backend.graph.workflow import ContractAnalysisWorkflow

def test_contract_analysis():
    """Test the complete contract analysis workflow"""

    print("🧪 Testing Legal Contract Risk Analysis System")
    print("=" * 50)

    # Initialize workflow
    workflow = ContractAnalysisWorkflow()

    # Test contract file
    contract_file = "data/contracts/sample_contract.txt"

    if not os.path.exists(contract_file):
        print(f"❌ Test contract file not found: {contract_file}")
        return False

    print(f"📄 Analyzing contract: {contract_file}")

    try:
        # Run analysis
        result = workflow.analyze_contract(
            file_path=contract_file,
            contract_id="TEST-001"
        )

        if result["success"]:
            print("✅ Analysis completed successfully!")
            print(f"📋 Contract ID: {result['contract_id']}")

            risk_assessment = result["risk_assessment"]
            print(f"⚠️  Overall Risk Level: {risk_assessment['overall_risk']}")
            print(f"📝 Number of clauses analyzed: {len(risk_assessment['clauses'])}")
            print(f"🚨 Policy violations found: {len(risk_assessment['policy_violations'])}")

            print("\n📋 Risk Assessment Summary:")
            print("-" * 30)

            # Show high-risk clauses
            high_risk_clauses = [
                clause for clause in risk_assessment['clauses']
                if clause.get('risk_level') in ['HIGH', 'CRITICAL']
            ]

            if high_risk_clauses:
                print(f"🚨 High-risk clauses ({len(high_risk_clauses)}):")
                for clause in high_risk_clauses:
                    print(f"  • {clause['clause']}: {clause['risk_level']} - {clause.get('risk_reason', 'N/A')}")
            else:
                print("✅ No high-risk clauses identified")

            # Show recommendations
            print(f"\n💡 Recommendations ({len(risk_assessment['recommendations'])}):")
            for rec in risk_assessment['recommendations']:
                print(f"  • {rec}")

            return True

        else:
            print("❌ Analysis failed!")
            print(f"Errors: {result.get('errors', [])}")
            print(f"Status: {result.get('status', 'unknown')}")
            return False

    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_contract_analysis()
    sys.exit(0 if success else 1)