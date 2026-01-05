#!/usr/bin/env python3
"""
Quick Demo Script - Blockchain Security Tool
Run this to see all features in action!
"""

import os
import sys
import time

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*80)
    print(f"  {text}")
    print("="*80 + "\n")

def print_section(text):
    """Print section header"""
    print("\n" + "-"*80)
    print(f"  {text}")
    print("-"*80)

def wait_for_user():
    """Wait for user to press Enter"""
    input("\nPress Enter to continue...")

def main():
    """Run comprehensive demo"""
    
    print_header("BLOCKCHAIN SECURITY TOOL - QUICK DEMO")
    print("This demo will showcase all major features of the tool.")
    print("Each section will demonstrate a different capability.")
    wait_for_user()
    
    # Import the tool
    try:
        from blockchain_security_tool import (
            BlockchainSecurityTool,
            CryptographicTools,
            Blockchain
        )
    except ImportError as e:
        print(f"Error importing tool: {e}")
        print("\nMake sure blockchain_security_tool.py is in the same directory!")
        sys.exit(1)
    
    # Demo 1: Initialize Tool
    print_header("DEMO 1: Initialize Blockchain Security Tool")
    print("Creating tool with difficulty level 2 (fast mining for demo)...")
    tool = BlockchainSecurityTool(difficulty=2)
    print("✓ Tool initialized successfully!")
    print(f"  - Blockchain created with genesis block")
    print(f"  - Security database initialized")
    print(f"  - All components ready")
    wait_for_user()
    
    # Demo 2: Blockchain Operations
    print_header("DEMO 2: Blockchain Operations")
    print("Adding blocks to the blockchain...")
    
    for i in range(3):
        print(f"\nMining block {i+1}...")
        start_time = time.time()
        block = tool.blockchain.add_block({
            "type": "demo_data",
            "message": f"Demo block {i+1}",
            "value": (i+1) * 100
        })
        mining_time = time.time() - start_time
        print(f"✓ Block mined in {mining_time:.2f}s")
        print(f"  Hash: {block.hash[:32]}...")
        print(f"  Nonce: {block.nonce}")
    
    print("\nBlockchain Status:")
    chain_info = tool.blockchain.get_chain_info()
    print(f"  Length: {chain_info['length']} blocks")
    print(f"  Difficulty: {chain_info['difficulty']}")
    print(f"  Valid: {chain_info['is_valid']}")
    wait_for_user()
    
    # Demo 3: Cryptographic Tools
    print_header("DEMO 3: Cryptographic Tools")
    crypto = CryptographicTools()
    
    print("Generating blockchain addresses...")
    for i in range(3):
        address = crypto.generate_address()
        print(f"  Address {i+1}: {address}")
    
    print("\nHashing data with different algorithms...")
    data = "Blockchain Security Demo"
    print(f"  Data: '{data}'")
    print(f"  SHA-256:  {crypto.hash_data(data, 'sha256')[:32]}...")
    print(f"  SHA-512:  {crypto.hash_data(data, 'sha512')[:32]}...")
    print(f"  SHA3-256: {crypto.hash_data(data, 'sha3_256')[:32]}...")
    print(f"  BLAKE2b:  {crypto.hash_data(data, 'blake2b')[:32]}...")
    
    print("\nCreating Merkle tree...")
    transactions = ["tx1_abc", "tx2_def", "tx3_ghi", "tx4_jkl"]
    merkle_root = crypto.merkle_root(transactions)
    print(f"  Transactions: {len(transactions)}")
    print(f"  Merkle Root: {merkle_root[:32]}...")
    wait_for_user()
    
    # Demo 4: File Integrity Monitoring
    print_header("DEMO 4: File Integrity Monitoring")
    
    # Create test file
    test_file = "demo_test_file.txt"
    print(f"Creating test file: {test_file}")
    with open(test_file, 'w') as f:
        f.write("Original content for integrity testing\n")
        f.write("This file will be monitored by the blockchain\n")
    
    print(f"\nRegistering file with blockchain...")
    file_hash = tool.file_monitor.register_file(test_file)
    print(f"✓ File registered!")
    print(f"  Hash: {file_hash[:32]}...")
    
    print(f"\nVerifying unmodified file...")
    is_valid, message = tool.file_monitor.verify_file(test_file)
    print(f"  {'✓' if is_valid else '✗'} {message}")
    
    print(f"\nModifying file...")
    with open(test_file, 'a') as f:
        f.write("MODIFIED CONTENT - This should be detected!\n")
    
    print(f"\nVerifying modified file...")
    is_valid, message = tool.file_monitor.verify_file(test_file)
    print(f"  {'✓' if is_valid else '✗'} {message}")
    
    # Cleanup test file
    os.remove(test_file)
    print(f"\n✓ Test file cleaned up")
    wait_for_user()
    
    # Demo 5: Transaction Analysis
    print_header("DEMO 5: Transaction Analysis")
    
    print("Creating normal transactions...")
    for i in range(3):
        sender = crypto.generate_address()
        receiver = crypto.generate_address()
        amount = 100.0 * (i + 1)
        
        result = tool.create_transaction(sender, receiver, amount)
        print(f"\n✓ Transaction {i+1} created")
        print(f"  Amount: {amount}")
        print(f"  TX Hash: {result['transaction']['tx_hash'][:32]}...")
        print(f"  Block: {result['block_hash'][:32]}...")
        if result['alerts']:
            print(f"  ⚠ Alerts: {len(result['alerts'])}")
    
    print("\n\nCreating LARGE transaction (should trigger alert)...")
    result = tool.create_transaction(
        crypto.generate_address(),
        crypto.generate_address(),
        2500000.0  # Very large amount
    )
    print(f"✓ Large transaction created")
    print(f"  Amount: 2,500,000")
    if result['alerts']:
        print(f"  🚨 ALERTS TRIGGERED: {len(result['alerts'])}")
        for alert in result['alerts']:
            print(f"    - [{alert['severity']}] {alert['alert_type']}")
            print(f"      {alert['description']}")
    wait_for_user()
    
    # Demo 6: Smart Contract Analysis
    print_header("DEMO 6: Smart Contract Analysis")
    
    if os.path.exists("example_vulnerable_contract.sol"):
        print("Analyzing example_vulnerable_contract.sol...")
        print("This contract contains intentional vulnerabilities for testing.\n")
        
        report = tool.analyze_smart_contract_file("example_vulnerable_contract.sol")
        print(report)
    else:
        print("⚠ example_vulnerable_contract.sol not found")
        print("Skipping smart contract analysis demo")
    
    wait_for_user()
    
    # Demo 7: Security Reporting
    print_header("DEMO 7: Security Reporting")
    
    print("Generating comprehensive security report...\n")
    report = tool.generate_security_report()
    print(report)
    
    print("\nQuerying recent alerts from database...")
    alerts = tool.database.get_alerts(limit=5)
    print(f"Found {len(alerts)} recent alerts:")
    for alert in alerts[:3]:
        print(f"  • [{alert['severity']}] {alert['alert_type']}")
        print(f"    {alert['description']}")
    
    wait_for_user()
    
    # Demo 8: Blockchain Export
    print_header("DEMO 8: Blockchain Export")
    
    export_file = "demo_blockchain_export.json"
    print(f"Exporting blockchain to {export_file}...")
    tool.export_blockchain(export_file)
    print(f"✓ Blockchain exported successfully!")
    
    if os.path.exists(export_file):
        size = os.path.getsize(export_file)
        print(f"  File size: {size} bytes")
        print(f"  Blocks exported: {len(tool.blockchain.chain)}")
        
        # Cleanup
        os.remove(export_file)
        print(f"  ✓ Export file cleaned up")
    
    wait_for_user()
    
    # Demo 9: Blockchain Validation
    print_header("DEMO 9: Blockchain Integrity Validation")
    
    print("Validating entire blockchain...")
    result = tool.verify_blockchain_integrity()
    
    print(f"\nValidation Results:")
    print(f"  Valid: {'✓ YES' if result['is_valid'] else '✗ NO'}")
    print(f"  Chain Length: {result['chain_length']} blocks")
    print(f"  Latest Block: {result['latest_block'][:32]}...")
    
    if result['error']:
        print(f"  Error: {result['error']}")
    else:
        print(f"  ✓ All blocks verified successfully!")
    
    wait_for_user()
    
    # Final Summary
    print_header("DEMO COMPLETE - SUMMARY")
    
    print("✓ Demonstrations completed successfully!\n")
    print("Features demonstrated:")
    print("  1. ✓ Blockchain initialization and mining")
    print("  2. ✓ Cryptographic tools (hashing, addresses, Merkle trees)")
    print("  3. ✓ File integrity monitoring")
    print("  4. ✓ Transaction creation and analysis")
    print("  5. ✓ Smart contract vulnerability detection")
    print("  6. ✓ Security reporting")
    print("  7. ✓ Blockchain export")
    print("  8. ✓ Chain validation")
    
    print("\nGenerated files:")
    print(f"  • blockchain_security.log - Operation logs")
    print(f"  • blockchain_security.db - Security database")
    
    print("\nNext steps:")
    print("  • Run: python blockchain_security_tool.py (interactive mode)")
    print("  • Run: python test_example.py (all demos)")
    print("  • Read: TUTORIAL.md (comprehensive guide)")
    print("  • Read: QUICKSTART.md (quick reference)")
    
    print("\n" + "="*80)
    print("Thank you for trying the Blockchain Security Tool!")
    print("For educational purposes - Learn blockchain security concepts")
    print("="*80 + "\n")
    
    # Cleanup
    tool.cleanup()
    print("✓ Resources cleaned up")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nError during demo: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
