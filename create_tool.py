#!/usr/bin/env python3
# Script to create blockchain_security_tool.py

content = '''"""
Advanced Blockchain Security Analysis & Monitoring Tool
"""
import hashlib, json, os, time, logging, re, sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from collections import defaultdict
from enum import Enum

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[logging.FileHandler('blockchain_security.log'), logging.StreamHandler()])
logger = logging.getLogger(__name__)

class VulnerabilityType(Enum):
    REENTRANCY = "Reentrancy Attack"
    INTEGER_OVERFLOW = "Integer Overflow/Underflow"
    UNCHECKED_CALL = "Unchecked External Call"
    ACCESS_CONTROL = "Access Control Issue"
    TIMESTAMP_DEPENDENCE = "Timestamp Dependence"
    DELEGATECALL = "Delegatecall Vulnerability"
    TX_ORIGIN = "tx.origin Authentication"
    UNINITIALIZED_STORAGE = "Uninitialized Storage Pointer"
    DENIAL_OF_SERVICE = "Denial of Service"
    FRONT_RUNNING = "Front-Running Vulnerability"

@dataclass
class Block:
    index: int
    timestamp: float
    data: Dict[str, Any]
    previous_hash: str
    nonce: int = 0
    hash: str = ""
    def calculate_hash(self) -> str:
        return hashlib.sha256(json.dumps({"index": self.index, "timestamp": self.timestamp, "data": self.data, "previous_hash": self.previous_hash, "nonce": self.nonce}, sort_keys=True).encode()).hexdigest()

@dataclass
class Transaction:
    sender: str
    receiver: str
    amount: float
    timestamp: float
    signature: Optional[str] = None
    tx_hash: Optional[str] = None
    def calculate_hash(self) -> str:
        return hashlib.sha256(f"{self.sender}{self.receiver}{self.amount}{self.timestamp}".encode()).hexdigest()

@dataclass
class SecurityAlert:
    alert_type: str
    severity: str
    description: str
    timestamp: float
    details: Dict[str, Any]

class Blockchain:
    def __init__(self, difficulty: int = 4):
        self.chain, self.difficulty, self.pending_transactions, self.mining_reward = [], difficulty, [], 10
        self.create_genesis_block()
    def create_genesis_block(self):
        genesis_block = Block(0, time.time(), {"message": "Genesis Block"}, "0")
        genesis_block.hash = genesis_block.calculate_hash()
        self.chain.append(genesis_block)
        logger.info("Genesis block created")
    def get_latest_block(self):
        return self.chain[-1]
    def mine_block(self, block):
        target, start_time = "0" * self.difficulty, time.time()
        logger.info(f"Mining block {block.index}...")
        while block.hash[:self.difficulty] != target:
            block.nonce += 1
            block.hash = block.calculate_hash()
        logger.info(f"Block mined! Hash: {block.hash} (Time: {time.time()-start_time:.2f}s, Nonce: {block.nonce})")
        return block
    def add_block(self, data):
        new_block = Block(len(self.chain), time.time(), data, self.get_latest_block().hash)
        new_block = self.mine_block(new_block)
        self.chain.append(new_block)
        return new_block
    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current, previous = self.chain[i], self.chain[i-1]
            if current.hash != current.calculate_hash(): return False, f"Block {i} has invalid hash"
            if current.previous_hash != previous.hash: return False, f"Block {i} has invalid previous hash"
            if not current.hash.startswith("0" * self.difficulty): return False, f"Block {i} has invalid proof of work"
        return True, None
    def get_chain_info(self):
        return {"length": len(self.chain), "difficulty": self.difficulty, "latest_block": self.get_latest_block().hash, "is_valid": self.is_chain_valid()[0]}

class SmartContractAnalyzer:
    def __init__(self):
        self.vulnerability_patterns = {
            VulnerabilityType.REENTRANCY: [r'\\.call\\.value\\(', r'\\.call\\{value:', r'external.*call.*before.*state.*change'],
            VulnerabilityType.INTEGER_OVERFLOW: [r'\\+\\+(?!.*require)', r'\\+=(?!.*require)', r'\\*=(?!.*SafeMath)'],
            VulnerabilityType.UNCHECKED_CALL: [r'\\.call\\(', r'\\.delegatecall\\(', r'\\.send\\('],
            VulnerabilityType.TX_ORIGIN: [r'tx\\.origin'],
            VulnerabilityType.TIMESTAMP_DEPENDENCE: [r'block\\.timestamp', r'now\\s*[=<>]'],
            VulnerabilityType.ACCESS_CONTROL: [r'function.*public(?!.*onlyOwner)', r'selfdestruct\\(', r'suicide\\(']
        }
    def analyze_contract(self, contract_code):
        alerts = []
        for vuln_type, patterns in self.vulnerability_patterns.items():
            for pattern in patterns:
                for match in re.finditer(pattern, contract_code, re.IGNORECASE):
                    line_num = contract_code[:match.start()].count('\\n') + 1
                    alerts.append(SecurityAlert(vuln_type.value, self._get_severity(vuln_type), f"Potential {vuln_type.value} detected at line {line_num}", time.time(), {"line": line_num, "code_snippet": match.group(), "pattern": pattern}))
        return alerts
    def _get_severity(self, vuln_type):
        if vuln_type in [VulnerabilityType.REENTRANCY, VulnerabilityType.ACCESS_CONTROL]: return "CRITICAL"
        elif vuln_type in [VulnerabilityType.INTEGER_OVERFLOW, VulnerabilityType.UNCHECKED_CALL]: return "HIGH"
        else: return "MEDIUM"
    def generate_report(self, alerts):
        if not alerts: return "✓ No vulnerabilities detected"
        report = f"\\n{'='*70}\\nSMART CONTRACT SECURITY ANALYSIS REPORT\\n{'='*70}\\nTotal Issues Found: {len(alerts)}\\nTimestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n{'='*70}\\n\\n"
        by_severity = defaultdict(list)
        for alert in alerts: by_severity[alert.severity].append(alert)
        for severity in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
            if severity in by_severity:
                report += f"\\n{severity} SEVERITY ({len(by_severity[severity])} issues):\\n" + "-" * 70 + "\\n"
                for alert in by_severity[severity]:
                    report += f"  • {alert.alert_type}\\n    {alert.description}\\n    Line: {alert.details.get('line', 'N/A')}\\n    Code: {alert.details.get('code_snippet', 'N/A')}\\n\\n"
        return report

class FileIntegrityMonitor:
    def __init__(self, blockchain):
        self.blockchain, self.file_registry = blockchain, {}
    def register_file(self, filepath):
        try:
            if not os.path.exists(filepath): logger.error(f"File not found: {filepath}"); return None
            file_hash = self._calculate_file_hash(filepath)
            self.blockchain.add_block({"action": "register_file", "filepath": filepath, "hash": file_hash, "size": os.path.getsize(filepath), "timestamp": time.time()})
            self.file_registry[filepath] = file_hash
            logger.info(f"File registered: {filepath}")
            return file_hash
        except Exception as e: logger.error(f"Error registering file: {e}"); return None
    def verify_file(self, filepath):
        if filepath not in self.file_registry: return False, "File not registered"
        current_hash, original_hash = self._calculate_file_hash(filepath), self.file_registry[filepath]
        return (True, "File integrity verified") if current_hash == original_hash else (False, f"File modified! Original: {original_hash}, Current: {current_hash}")
    def _calculate_file_hash(self, filepath):
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""): sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

class TransactionAnalyzer:
    def __init__(self):
        self.transaction_history = []
    def analyze_transaction(self, transaction):
        alerts = []
        if transaction.amount > 1000000:
            alerts.append(SecurityAlert("Large Transaction", "HIGH", f"Unusually large transaction detected: {transaction.amount}", time.time(), asdict(transaction)))
        recent_txs = [tx for tx in self.transaction_history if time.time() - tx.timestamp < 60]
        if len(recent_txs) > 10:
            alerts.append(SecurityAlert("Rapid Transactions", "MEDIUM", f"High transaction frequency detected: {len(recent_txs)} in 1 minute", time.time(), {"count": len(recent_txs)}))
        self.transaction_history.append(transaction)
        return alerts
    def detect_patterns(self, transactions):
        if not transactions: return {}
        total_volume, address_activity = sum(tx.amount for tx in transactions), defaultdict(int)
        for tx in transactions: address_activity[tx.sender] += 1; address_activity[tx.receiver] += 1
        return {"total_transactions": len(transactions), "total_volume": total_volume, "average_amount": total_volume/len(transactions), "most_active_addresses": sorted(address_activity.items(), key=lambda x: x[1], reverse=True)[:5], "time_span": transactions[-1].timestamp - transactions[0].timestamp if len(transactions) > 1 else 0}

class CryptographicTools:
    @staticmethod
    def generate_address():
        return "0x" + hashlib.sha256(os.urandom(32)).hexdigest()[:40]
    @staticmethod
    def hash_data(data, algorithm="sha256"):
        algorithms = {"sha256": hashlib.sha256, "sha512": hashlib.sha512, "sha3_256": hashlib.sha3_256, "blake2b": hashlib.blake2b}
        if algorithm not in algorithms: raise ValueError(f"Unsupported algorithm: {algorithm}")
        return algorithms[algorithm](data.encode()).hexdigest()
    @staticmethod
    def merkle_root(transactions):
        if not transactions: return ""
        if len(transactions) == 1: return transactions[0]
        if len(transactions) % 2 != 0: transactions.append(transactions[-1])
        new_level = [hashlib.sha256((transactions[i] + transactions[i+1]).encode()).hexdigest() for i in range(0, len(transactions), 2)]
        return CryptographicTools.merkle_root(new_level)

class SecurityDatabase:
    def __init__(self, db_path="blockchain_security.db"):
        self.db_path, self.conn = db_path, sqlite3.connect(db_path)
        self._initialize_database()
    def _initialize_database(self):
        cursor = self.conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS security_alerts (id INTEGER PRIMARY KEY AUTOINCREMENT, alert_type TEXT, severity TEXT, description TEXT, timestamp REAL, details TEXT)''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS file_integrity (id INTEGER PRIMARY KEY AUTOINCREMENT, filepath TEXT UNIQUE, file_hash TEXT, registered_at REAL, last_verified REAL)''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS transactions (id INTEGER PRIMARY KEY AUTOINCREMENT, tx_hash TEXT UNIQUE, sender TEXT, receiver TEXT, amount REAL, timestamp REAL)''')
        self.conn.commit()
    def store_alert(self, alert):
        cursor = self.conn.cursor()
        cursor.execute('''INSERT INTO security_alerts (alert_type, severity, description, timestamp, details) VALUES (?, ?, ?, ?, ?)''', (alert.alert_type, alert.severity, alert.description, alert.timestamp, json.dumps(alert.details)))
        self.conn.commit()
    def get_alerts(self, severity=None, limit=100):
        cursor = self.conn.cursor()
        cursor.execute('''SELECT * FROM security_alerts WHERE severity = ? ORDER BY timestamp DESC LIMIT ?''' if severity else '''SELECT * FROM security_alerts ORDER BY timestamp DESC LIMIT ?''', (severity, limit) if severity else (limit,))
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
    def close(self):
        self.conn.close()

class BlockchainSecurityTool:
    def __init__(self, difficulty=4):
        self.blockchain, self.contract_analyzer, self.file_monitor, self.tx_analyzer, self.crypto_tools, self.database = Blockchain(difficulty), SmartContractAnalyzer(), None, TransactionAnalyzer(), CryptographicTools(), SecurityDatabase()
        self.file_monitor = FileIntegrityMonitor(self.blockchain)
        logger.info("Blockchain Security Tool initialized")
    def analyze_smart_contract_file(self, filepath):
        try:
            with open(filepath, 'r') as f: contract_code = f.read()
            alerts = self.contract_analyzer.analyze_contract(contract_code)
            for alert in alerts: self.database.store_alert(alert)
            return self.contract_analyzer.generate_report(alerts)
        except Exception as e: logger.error(f"Error analyzing contract: {e}"); return f"Error: {e}"
    def verify_blockchain_integrity(self):
        is_valid, error = self.blockchain.is_chain_valid()
        return {"is_valid": is_valid, "error": error, "chain_length": len(self.blockchain.chain), "latest_block": self.blockchain.get_latest_block().hash}
    def create_transaction(self, sender, receiver, amount):
        tx = Transaction(sender, receiver, amount, time.time())
        tx.tx_hash = tx.calculate_hash()
        alerts = self.tx_analyzer.analyze_transaction(tx)
        block = self.blockchain.add_block({"type": "transaction", "tx_hash": tx.tx_hash, "sender": sender, "receiver": receiver, "amount": amount})
        return {"transaction": asdict(tx), "block_hash": block.hash, "alerts": [asdict(alert) for alert in alerts]}
    def generate_security_report(self):
        chain_info = self.blockchain.get_chain_info()
        alerts = self.database.get_alerts(limit=10)
        report = f"\\n{'='*80}\\nBLOCKCHAIN SECURITY COMPREHENSIVE REPORT\\n{'='*80}\\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n\\nBLOCKCHAIN STATUS:\\n  • Chain Length: {chain_info['length']} blocks\\n  • Difficulty: {chain_info['difficulty']}\\n  • Valid: {chain_info['is_valid']}\\n  • Latest Block: {chain_info['latest_block']}\\n\\nRECENT SECURITY ALERTS ({len(alerts)}):\\n"
        for alert in alerts[:5]: report += f"  • [{alert['severity']}] {alert['alert_type']}: {alert['description']}\\n"
        return report + f"\\n{'='*80}\\n"
    def export_blockchain(self, filepath):
        with open(filepath, 'w') as f: json.dump([{"index": b.index, "timestamp": b.timestamp, "data": b.data, "previous_hash": b.previous_hash, "nonce": b.nonce, "hash": b.hash} for b in self.blockchain.chain], f, indent=2)
        logger.info(f"Blockchain exported to {filepath}")
    def cleanup(self):
        self.database.close()
'''

with open('blockchain_security_tool.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✓ blockchain_security_tool.py created successfully!")
