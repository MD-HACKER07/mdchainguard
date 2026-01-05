"""
Example usage and testing script for Blockchain Security Tool
Educational demonstration of all features
"""

from blockchain_security_tool import (
    BlockchainSecurityTool,
    Transaction,
    CryptographicTools
)
import time
import os


def demo_smart_contract_analysis():
    """Demonstrate smart contract vulnerability analysis"""
    print("\n" + "="*80)
    print("DEMO 1: Smart Contract Vulnerability Analysis")
    print("="*80)
    
    tool = BlockchainSecurityTool(difficulty=2)
    
    # Analyze the example vulnerable contract
    if os.path.exists("example_vulnerable_contract.sol"):
        print("\nAnalyzing example_vulnerable_contract.sol...")
        report = tool.analyze_smart_contract_file("example_vulnerable_contract.sol")
        print(report)
    else:
        print("⚠ example_vulnerable_contract.sol not found")
    
    tool.cleanup()


def demo_file_integrity():
    """Demonstrate file integrity monitoring"""
    print("\n" + "="*80)
    print("DEMO 2: File Integrity Monitoring")
    print("="*80)
    
    tool = BlockchainSecurityTool(difficulty=2)
    
    # Create a test file
    test_file = "test_integrity.txt"
    with open(test_file, 'w') as f:
        f.write("Original content for integrity testing")
    
    print(f"\n1. Registering file: {test_file}")
    file_hash = tool.file_monitor.register_file(test_file)
    print(f"   ✓ File hash: {file_hash}")
    
    print(f"\n2. Verifying unmodified file...")
    is_valid, message = tool.file_monitor.verify_file(test_file)
    print(f"   {'✓' if is_valid else '✗'} {message}")
    
    # Modify the file
    print(f"\n3. Modifying file...")
    with open(test_file, 'a') as f:
        f.write("\nModified content!")
    
    print(f"\n4. Verifying modified file...")
    is_valid, message = tool.file_monitor.verify_file(test_file)
    print(f"   {'✓' if is_valid else '✗'} {message}")
    
    # Cleanup
    os.remove(test_file)
    tool.cleanup()


def demo_blockchain_operations():
    """Demonstrate blockchain operations"""
    print("\n" + "="*80)
    print("DEMO 3: Blockchain Operations")
    print("="*80)
    
    tool = BlockchainSecurityTool(difficulty=2)
    
    print("\n1. Initial blockchain state:")
    chain_info = tool.blockchain.get_chain_info()
    print(f"   Length: {chain_info['length']}")
    print(f"   Difficulty: {chain_info['difficulty']}")
    print(f"   Valid: {chain_info['is_valid']}")
    
    print("\n2. Adding blocks with data...")
    for i in range(3):
        data = {"message": f"Block {i+1} data", "value": i * 100}
        block = tool.blockchain.add_block(data)
        print(f"   ✓ Block {block.index} mined: {block.hash[:16]}...")
    
    print("\n3. Final blockchain state:")
    chain_info = tool.blockchain.get_chain_info()
    print(f"   Length: {chain_info['length']}")
    print(f"   Valid: {chain_info['is_valid']}")
    
    print("\n4. Verifying blockchain integrity...")
    result = tool.verify_blockchain_integrity()
    print(f"   {'✓' if result['is_valid'] else '✗'} Blockchain is {'valid' if result['is_valid'] else 'invalid'}")
    
    tool.cleanup()


def demo_transaction_analysis():
    """Demonstrate transaction analysis"""
    print("\n" + "="*80)
    print("DEMO 4: Transaction Analysis")
    print("="*80)
    
    tool = BlockchainSecurityTool(difficulty=2)
    crypto = CryptographicTools()
    
    print("\n1. Creating normal transactions...")
    for i in range(3):
        sender = crypto.generate_address()
        receiver = crypto.generate_address()
        amount = 100.0 * (i + 1)
        
        result = tool.create_transaction(sender, receiver, amount)
        print(f"   ✓ TX {i+1}: {amount} units")
        print(f"     Hash: {result['transaction']['tx_hash'][:16]}...")
        if result['alerts']:
            print(f"     ⚠ Alerts: {len(result['alerts'])}")
    
    print("\n2. Creating suspicious large transaction...")
    result = tool.create_transaction(
        crypto.generate_address(),
        crypto.generate_address(),
        2000000.0  # Large amount
    )
    print(f"   ✓ Large TX created")
    print(f"     Amount: 2,000,000")
    if result['alerts']:
        print(f"     ⚠ ALERTS TRIGGERED: {len(result['alerts'])}")
        for alert in result['alerts']:
            print(f"       - [{alert['severity']}] {alert['alert_type']}")
    
    print("\n3. Creating rapid transactions...")
    for i in range(12):
        tool.create_transaction(
            crypto.generate_address(),
            crypto.generate_address(),
            50.0
        )
    print(f"   ✓ 12 rapid transactions created")
    print(f"   ⚠ Should trigger rapid transaction alert")
    
    tool.cleanup()


def demo_cryptographic_tools():
    """Demonstrate cryptographic utilities"""
    print("\n" + "="*80)
    print("DEMO 5: Cryptographic Tools")
    print("="*80)
    
    crypto = CryptographicTools()
    
    print("\n1. Address Generation:")
    for i in range(3):
        address = crypto.generate_address()
        print(f"   Address {i+1}: {address}")
    
    print("\n2. Hash Functions:")
    data = "Hello, Blockchain Security!"
    print(f"   Data: {data}")
    print(f"   SHA-256:  {crypto.hash_data(data, 'sha256')}")
    print(f"   SHA-512:  {crypto.hash_data(data, 'sha512')[:64]}...")
    print(f"   SHA3-256: {crypto.hash_data(data, 'sha3_256')}")
    print(f"   BLAKE2b:  {crypto.hash_data(data, 'blake2b')}")
    
    print("\n3. Merkle Tree:")
    transactions = [
        "tx1_hash_abc123",
        "tx2_hash_def456",
        "tx3_hash_ghi789",
        "tx4_hash_jkl012"
    ]
    merkle_root = crypto.merkle_root(transactions)
    print(f"   Transactions: {len(transactions)}")
    print(f"   Merkle Root: {merkle_root}")


def demo_security_reporting():
    """Demonstrate security reporting"""
    print("\n" + "="*80)
    print("DEMO 6: Security Reporting")
    print("="*80)
    
    tool = BlockchainSecurityTool(difficulty=2)
    
    # Generate some activity
    print("\n1. Generating blockchain activity...")
    
    # Add some blocks
    for i in range(3):
        tool.blockchain.add_block({"data": f"Block {i}"})
    
    # Create transactions
    crypto = CryptographicTools()
    tool.create_transaction(crypto.generate_address(), crypto.generate_address(), 500)
    tool.create_transaction(crypto.generate_address(), crypto.generate_address(), 1500000)
    
    # Analyze a contract if available
    if os.path.exists("example_vulnerable_contract.sol"):
        tool.analyze_smart_contract_file("example_vulnerable_contract.sol")
    
    print("\n2. Generating comprehensive security report...")
    report = tool.generate_security_report()
    print(report)
    
    print("\n3. Viewing recent alerts...")
    alerts = tool.database.get_alerts(limit=5)
    print(f"   Total alerts: {len(alerts)}")
    for alert in alerts[:3]:
        print(f"   • [{alert['severity']}] {alert['alert_type']}")
    
    tool.cleanup()


def demo_blockchain_export():
    """Demonstrate blockchain export"""
    print("\n" + "="*80)
    print("DEMO 7: Blockchain Export")
    print("="*80)
    
    tool = BlockchainSecurityTool(difficulty=2)
    
    print("\n1. Creating blockchain with data...")
    for i in range(5):
        tool.blockchain.add_block({
            "type": "demo_data",
            "index": i,
            "message": f"Demo block {i}"
        })
    
    print("\n2. Exporting blockchain...")
    export_file = "blockchain_export_demo.json"
    tool.export_blockchain(export_file)
    print(f"   ✓ Exported to {export_file}")
    
    # Show file size
    if os.path.exists(export_file):
        size = os.path.getsize(export_file)
        print(f"   File size: {size} bytes")
        
        # Cleanup
        os.remove(export_file)
        print(f"   ✓ Cleanup complete")
    
    tool.cleanup()


def run_all_demos():
    """Run all demonstration functions"""
    print("\n" + "="*80)
    print("BLOCKCHAIN SECURITY TOOL - COMPREHENSIVE DEMONSTRATION")
    print("Educational Purpose: Testing All Features")
    print("="*80)
    
    demos = [
        ("Smart Contract Analysis", demo_smart_contract_analysis),
        ("File Integrity Monitoring", demo_file_integrity),
        ("Blockchain Operations", demo_blockchain_operations),
        ("Transaction Analysis", demo_transaction_analysis),
        ("Cryptographic Tools", demo_cryptographic_tools),
        ("Security Reporting", demo_security_reporting),
        ("Blockchain Export", demo_blockchain_export)
    ]
    
    for name, demo_func in demos:
        try:
            demo_func()
            time.sleep(1)  # Brief pause between demos
        except Exception as e:
            print(f"\n✗ Error in {name}: {e}")
    
    print("\n" + "="*80)
    print("DEMONSTRATION COMPLETE")
    print("="*80)
    print("\nAll features have been demonstrated.")
    print("Check blockchain_security.log for detailed logs.")
    print("Check blockchain_security.db for stored data.")
    print("\n")


if __name__ == "__main__":
    # Run all demonstrations
    run_all_demos()
    
    # Or run individual demos:
    # demo_smart_contract_analysis()
    # demo_file_integrity()
    # demo_blockchain_operations()
    # demo_transaction_analysis()
    # demo_cryptographic_tools()
    # demo_security_reporting()
    # demo_blockchain_export()
