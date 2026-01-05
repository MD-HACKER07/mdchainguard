import hashlib, json, os, time, logging, re, sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from collections import defaultdict
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VulnerabilityType(Enum):
    REENTRANCY = 'Reentrancy'
    ACCESS_CONTROL = 'Access Control'

@dataclass
class Block:
    index: int
    timestamp: float
    data: dict
    previous_hash: str
    nonce: int = 0
    hash: str = ''
    def calculate_hash(self):
        return hashlib.sha256(json.dumps({'index': self.index, 'timestamp': self.timestamp, 'data': self.data, 'previous_hash': self.previous_hash, 'nonce': self.nonce}, sort_keys=True).encode()).hexdigest()

@dataclass
class Transaction:
    sender: str
    receiver: str
    amount: float
    timestamp: float
    signature: str = None
    tx_hash: str = None
    def calculate_hash(self):
        return hashlib.sha256(f'{self.sender}{self.receiver}{self.amount}{self.timestamp}'.encode()).hexdigest()

@dataclass
class SecurityAlert:
    alert_type: str
    severity: str
    description: str
    timestamp: float
    details: dict

class Blockchain:
    def __init__(self, difficulty=4):
        self.chain, self.difficulty = [], difficulty
        g = Block(0, time.time(), {'msg': 'Genesis'}, '0')
        g.hash = g.calculate_hash()
        self.chain.append(g)
    def get_latest_block(self):
        return self.chain[-1]
    def mine_block(self, block):
        while not block.hash.startswith('0' * self.difficulty):
            block.nonce += 1
            block.hash = block.calculate_hash()
        return block
    def add_block(self, data):
        b = Block(len(self.chain), time.time(), data, self.get_latest_block().hash)
        b = self.mine_block(b)
        self.chain.append(b)
        return b
    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            if self.chain[i].hash != self.chain[i].calculate_hash():
                return False, f'Block {i} invalid'
        return True, None
    def get_chain_info(self):
        return {'length': len(self.chain), 'difficulty': self.difficulty, 'latest_block': self.get_latest_block().hash, 'is_valid': self.is_chain_valid()[0]}

class SmartContractAnalyzer:
    def __init__(self):
        self.patterns = {VulnerabilityType.REENTRANCY: [r'\.call\{value:'], VulnerabilityType.ACCESS_CONTROL: [r'selfdestruct\(']}
    def analyze_contract(self, code):
        alerts = []
        for vtype, patterns in self.patterns.items():
            for pattern in patterns:
                for m in re.finditer(pattern, code):
                    alerts.append(SecurityAlert(vtype.value, 'CRITICAL', f'{vtype.value} detected', time.time(), {'line': code[:m.start()].count(chr(10))+1}))
        return alerts
    def generate_report(self, alerts):
        return f'Found {len(alerts)} issues' if alerts else 'No issues'

class FileIntegrityMonitor:
    def __init__(self, blockchain):
        self.blockchain, self.registry = blockchain, {}
    def register_file(self, path):
        if os.path.exists(path):
            h = hashlib.sha256(open(path, 'rb').read()).hexdigest()
            self.blockchain.add_block({'file': path, 'hash': h})
            self.registry[path] = h
            return h
    def verify_file(self, path):
        if path in self.registry:
            return (hashlib.sha256(open(path, 'rb').read()).hexdigest() == self.registry[path], 'OK' if hashlib.sha256(open(path, 'rb').read()).hexdigest() == self.registry[path] else 'Modified')
        return False, 'Not registered'

class TransactionAnalyzer:
    def __init__(self):
        self.history = []
    def analyze_transaction(self, tx):
        alerts = []
        if tx.amount > 1000000:
            alerts.append(SecurityAlert('Large TX', 'HIGH', f'Amount: {tx.amount}', time.time(), {}))
        self.history.append(tx)
        return alerts

class CryptographicTools:
    @staticmethod
    def generate_address():
        return '0x' + hashlib.sha256(os.urandom(32)).hexdigest()[:40]
    @staticmethod
    def hash_data(data, algorithm='sha256'):
        return getattr(hashlib, algorithm)(data.encode()).hexdigest()
    @staticmethod
    def merkle_root(txs):
        if not txs: return ''
        if len(txs) == 1: return txs[0]
        if len(txs) % 2: txs.append(txs[-1])
        return CryptographicTools.merkle_root([hashlib.sha256((txs[i]+txs[i+1]).encode()).hexdigest() for i in range(0, len(txs), 2)])

class SecurityDatabase:
    def __init__(self, db='blockchain_security.db'):
        self.conn = sqlite3.connect(db)
        self.conn.execute('CREATE TABLE IF NOT EXISTS security_alerts (id INTEGER PRIMARY KEY, alert_type TEXT, severity TEXT, description TEXT, timestamp REAL, details TEXT)')
        self.conn.commit()
    def store_alert(self, alert):
        self.conn.execute('INSERT INTO security_alerts VALUES (NULL,?,?,?,?,?)', (alert.alert_type, alert.severity, alert.description, alert.timestamp, json.dumps(alert.details)))
        self.conn.commit()
    def get_alerts(self, severity=None, limit=100):
        c = self.conn.execute('SELECT * FROM security_alerts' + (' WHERE severity=?' if severity else '') + ' ORDER BY timestamp DESC LIMIT ?', (severity, limit) if severity else (limit,))
        return [dict(zip([d[0] for d in c.description], row)) for row in c.fetchall()]
    def close(self):
        self.conn.close()

class BlockchainSecurityTool:
    def __init__(self, difficulty=4):
        self.blockchain = Blockchain(difficulty)
        self.contract_analyzer = SmartContractAnalyzer()
        self.file_monitor = FileIntegrityMonitor(self.blockchain)
        self.tx_analyzer = TransactionAnalyzer()
        self.crypto_tools = CryptographicTools()
        self.database = SecurityDatabase()
    def analyze_smart_contract_file(self, path):
        try:
            alerts = self.contract_analyzer.analyze_contract(open(path).read())
            for a in alerts: self.database.store_alert(a)
            return self.contract_analyzer.generate_report(alerts)
        except: return 'Error'
    def verify_blockchain_integrity(self):
        v, e = self.blockchain.is_chain_valid()
        return {'is_valid': v, 'error': e, 'chain_length': len(self.blockchain.chain), 'latest_block': self.blockchain.get_latest_block().hash}
    def create_transaction(self, sender, receiver, amount):
        tx = Transaction(sender, receiver, amount, time.time())
        tx.tx_hash = tx.calculate_hash()
        alerts = self.tx_analyzer.analyze_transaction(tx)
        b = self.blockchain.add_block({'tx': tx.tx_hash, 'from': sender, 'to': receiver, 'amount': amount})
        return {'transaction': asdict(tx), 'block_hash': b.hash, 'alerts': [asdict(a) for a in alerts]}
    def generate_security_report(self):
        i = self.blockchain.get_chain_info()
        return f'Blocks: {i["length"]}, Valid: {i["is_valid"]}'
    def export_blockchain(self, path):
        json.dump([{'index': b.index, 'hash': b.hash, 'data': b.data} for b in self.blockchain.chain], open(path, 'w'), indent=2)
    def cleanup(self):
        self.database.close()
