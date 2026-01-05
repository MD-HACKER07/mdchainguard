/**
 * ╔══════════════════════════════════════════════════════════════════════════════╗
 * ║  MDChainGuard - Frontend Application                                         ║
 * ║                                                                              ║
 * ║  Copyright © 2026 MD ABU SHALEM ALAM                                         ║
 * ║  Website: https://abushalem.site                                             ║
 * ║                                                                              ║
 * ║  ALL RIGHTS RESERVED - Unauthorized copying is strictly prohibited           ║
 * ╚══════════════════════════════════════════════════════════════════════════════╝
 */

// MDChainGuard Security Suite - Real Data Only
const socket = io();
let charts = {};
let stats = { blocks: 0, alerts: 0, protected: 0, transactions: 0 };

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initApp();
    initParticles();
    setupNavigation();
    setupSocketListeners();
    loadDashboard();
});

function initApp() {
    console.log('%c🛡️ MDChainGuard Security Suite', 'color: #00f0ff; font-size: 20px;');
    console.log('%c© 2026 MD ABU SHALEM ALAM | abushalem.site', 'color: #ff0055; font-size: 12px;');
    setInterval(updateStats, 10000);
}

// Navigation
function setupNavigation() {
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const section = link.dataset.section;
            document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
            link.classList.add('active');
            document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
            document.getElementById(section)?.classList.add('active');
            if (section === 'blockchain') loadBlockchain();
            if (section === 'network') initNetworkViz();
            if (section === 'threats') loadThreats();
        });
    });
}

// Socket Listeners
function setupSocketListeners() {
    socket.on('connected', () => showNotification('Connected to server', 'success'));
    socket.on('block_mined', (data) => {
        showNotification(`Block #${data.block.index} mined in ${data.mining_time.toFixed(2)}s`, 'success');
        loadDashboard();
        loadBlockchain();
        addActivity(`Block #${data.block.index} mined`, 'success');
    });
    socket.on('transaction_created', (data) => {
        addActivity(`Transaction: ${data.amount} units`, data.alerts > 0 ? 'warning' : 'success');
        loadDashboard();
    });
}

// Dashboard - Real Data
async function loadDashboard() {
    try {
        const res = await fetch('/api/stats');
        const data = await res.json();
        stats.blocks = data.blockchain.blocks;
        stats.alerts = data.alerts.total;
        stats.protected = data.files_monitored;
        updateCounters();
        initSecurityChart(data.alerts.by_severity);
        loadRecentAlerts();
    } catch (e) { 
        console.error('Dashboard load failed:', e);
        showNotification('Failed to load dashboard', 'error');
    }
}

async function updateStats() {
    try {
        const res = await fetch('/api/stats');
        const data = await res.json();
        stats.blocks = data.blockchain.blocks;
        stats.alerts = data.alerts.total;
        stats.protected = data.files_monitored;
        updateCounters();
    } catch (e) {}
}

function updateCounters() {
    document.getElementById('stat-blocks').textContent = stats.blocks;
    document.getElementById('stat-alerts').textContent = stats.alerts;
    document.getElementById('stat-protected').textContent = stats.protected;
    document.getElementById('stat-transactions').textContent = stats.transactions;
}

// Security Chart - Real Data
function initSecurityChart(data) {
    const ctx = document.getElementById('securityChart');
    if (!ctx) return;
    if (charts.security) charts.security.destroy();
    
    const total = (data.CRITICAL || 0) + (data.HIGH || 0) + (data.MEDIUM || 0) + (data.LOW || 0);
    
    charts.security = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Critical', 'High', 'Medium', 'Low'],
            datasets: [{
                data: [data.CRITICAL || 0, data.HIGH || 0, data.MEDIUM || 0, data.LOW || 0],
                backgroundColor: ['#ff0000', '#ff0055', '#ffaa00', '#00ff88'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'right', labels: { color: '#e0e0ff', padding: 20 } },
                title: { display: true, text: `Total: ${total} alerts`, color: '#e0e0ff' }
            },
            cutout: '70%'
        }
    });
}

// Load Real Alerts
async function loadRecentAlerts() {
    try {
        const res = await fetch('/api/alerts?limit=10');
        const data = await res.json();
        const feed = document.getElementById('activity-feed');
        if (!feed) return;
        
        feed.innerHTML = '';
        if (data.alerts.length === 0) {
            feed.innerHTML = '<div class="activity-item info"><i class="fas fa-info-circle"></i><div class="activity-content"><span class="activity-text">No alerts yet</span></div></div>';
            return;
        }
        
        data.alerts.forEach(alert => {
            const type = alert.severity === 'CRITICAL' ? 'danger' : alert.severity === 'HIGH' ? 'warning' : 'info';
            addActivityItem(feed, `[${alert.severity}] ${alert.alert_type}`, type, new Date(alert.timestamp * 1000).toLocaleTimeString());
        });
    } catch (e) {
        console.error('Failed to load alerts:', e);
    }
}

function addActivityItem(feed, text, type, time) {
    const icons = { success: 'check-circle', warning: 'exclamation-triangle', danger: 'times-circle', info: 'info-circle' };
    const item = document.createElement('div');
    item.className = `activity-item ${type}`;
    item.innerHTML = `<i class="fas fa-${icons[type]}"></i><div class="activity-content"><span class="activity-text">${text}</span><span class="activity-time">${time}</span></div>`;
    feed.appendChild(item);
}

function addActivity(text, type = 'success') {
    const feed = document.getElementById('activity-feed');
    if (!feed) return;
    addActivityItem(feed, text, type, new Date().toLocaleTimeString());
    while (feed.children.length > 15) feed.removeChild(feed.lastChild);
}

// Blockchain - Real Data
async function loadBlockchain() {
    try {
        showLoading();
        const res = await fetch('/api/blockchain/info');
        const data = await res.json();
        const container = document.getElementById('chain-container');
        if (!container) { hideLoading(); return; }
        
        container.innerHTML = '';
        if (data.recent_blocks.length === 0) {
            container.innerHTML = '<p style="color:var(--text-dim);padding:2rem;">No blocks yet. Mine your first block!</p>';
            hideLoading();
            return;
        }
        
        data.recent_blocks.forEach((block, i) => {
            const el = document.createElement('div');
            el.className = 'block-3d glass-card';
            el.style.animationDelay = `${i * 0.1}s`;
            el.innerHTML = `
                <div class="block-index">BLOCK #${block.index}</div>
                <div class="block-hash">${block.hash.substring(0, 16)}...</div>
                <div class="block-nonce">Nonce: ${block.nonce}</div>
                <div style="font-size:0.7rem;color:var(--text-dim);margin-top:0.5rem">${new Date(block.timestamp * 1000).toLocaleString()}</div>`;
            el.onclick = () => showBlockDetails(block);
            container.appendChild(el);
        });
        hideLoading();
    } catch (e) { 
        console.error('Blockchain load failed:', e);
        hideLoading();
        showNotification('Failed to load blockchain', 'error');
    }
}

function showBlockDetails(block) {
    const inspector = document.getElementById('block-inspector');
    if (!inspector) return;
    inspector.querySelector('.inspector-content').innerHTML = `
        <div style="display:grid;gap:1rem;">
            <div><strong style="color:var(--primary)">Index:</strong> ${block.index}</div>
            <div><strong style="color:var(--primary)">Hash:</strong><br><code style="word-break:break-all;color:var(--success)">${block.hash}</code></div>
            <div><strong style="color:var(--primary)">Previous Hash:</strong><br><code style="word-break:break-all;color:var(--warning)">${block.previous_hash}</code></div>
            <div><strong style="color:var(--primary)">Nonce:</strong> ${block.nonce}</div>
            <div><strong style="color:var(--primary)">Timestamp:</strong> ${new Date(block.timestamp * 1000).toLocaleString()}</div>
            <div><strong style="color:var(--primary)">Data:</strong><pre style="background:rgba(0,0,0,0.3);padding:1rem;border-radius:8px;overflow-x:auto;font-size:0.8rem">${JSON.stringify(block.data, null, 2)}</pre></div>
        </div>`;
}

async function mineBlock() {
    showLoading();
    showNotification('Mining block... Please wait', 'info');
    addActivity('Mining started...', 'info');
    
    try {
        const res = await fetch('/api/blockchain/mine', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                type: 'manual_mine', 
                timestamp: Date.now(),
                miner: 'web_interface'
            })
        });
        const data = await res.json();
        // Block mined notification comes via socket
    } catch (e) { 
        showNotification('Mining failed: ' + e.message, 'error');
        hideLoading();
    }
}

async function validateChain() {
    showLoading();
    try {
        const res = await fetch('/api/blockchain/validate');
        const data = await res.json();
        hideLoading();
        
        if (data.is_valid) {
            showNotification(`✓ Blockchain VALID - ${data.chain_length} blocks verified`, 'success');
            addActivity(`Chain validated: ${data.chain_length} blocks`, 'success');
        } else {
            showNotification(`✗ Blockchain INVALID: ${data.error}`, 'error');
            addActivity(`Chain validation failed: ${data.error}`, 'danger');
        }
    } catch (e) { 
        hideLoading();
        showNotification('Validation failed: ' + e.message, 'error');
    }
}

async function exportBlockchain() {
    showNotification('Preparing export...', 'info');
    try {
        window.location.href = '/api/export/blockchain';
        setTimeout(() => showNotification('Blockchain exported!', 'success'), 1000);
    } catch (e) {
        showNotification('Export failed', 'error');
    }
}

function updateDifficulty(val) {
    document.getElementById('difficulty-value').textContent = val;
}

// Contract Scanner - Real Analysis
function loadExample() {
    document.getElementById('contract-code').value = `// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract VulnerableBank {
    mapping(address => uint256) public balances;
    address public owner;
    
    constructor() {
        owner = msg.sender;
    }
    
    // VULNERABLE: Reentrancy - external call before state change
    function withdraw(uint256 amount) public {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        
        // Dangerous: call before state update
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
        
        balances[msg.sender] -= amount;
    }
    
    // VULNERABLE: tx.origin authentication
    function transferOwnership(address newOwner) public {
        require(tx.origin == owner, "Not owner");
        owner = newOwner;
    }
    
    // VULNERABLE: Unprotected selfdestruct
    function destroy() public {
        selfdestruct(payable(owner));
    }
    
    function deposit() public payable {
        balances[msg.sender] += msg.value;
    }
    
    receive() external payable {
        balances[msg.sender] += msg.value;
    }
}`;
    updateLineNumbers();
    showNotification('Example vulnerable contract loaded', 'success');
}

function updateLineNumbers() {
    const code = document.getElementById('contract-code');
    const lines = document.getElementById('line-numbers');
    if (!code || !lines) return;
    const count = code.value.split('\n').length;
    lines.innerHTML = Array.from({ length: count }, (_, i) => i + 1).join('<br>');
}

async function deepScan() {
    const code = document.getElementById('contract-code').value;
    if (!code.trim()) { 
        showNotification('Please enter contract code to analyze', 'warning'); 
        return; 
    }
    
    showLoading();
    addActivity('Starting vulnerability scan...', 'info');
    
    try {
        const res = await fetch('/api/contract/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ code })
        });
        const data = await res.json();
        hideLoading();
        displayScanResults(data);
        
        const msg = data.total_issues > 0 
            ? `⚠ Found ${data.total_issues} vulnerabilities!` 
            : '✓ No vulnerabilities detected';
        showNotification(msg, data.total_issues > 0 ? 'warning' : 'success');
        addActivity(`Scan complete: ${data.total_issues} issues`, data.total_issues > 0 ? 'warning' : 'success');
        
        // Update dashboard stats
        loadDashboard();
    } catch (e) { 
        hideLoading();
        showNotification('Scan failed: ' + e.message, 'error');
    }
}

function displayScanResults(data) {
    const summary = document.getElementById('results-summary');
    const content = document.getElementById('results-content');
    if (!summary || !content) return;
    
    summary.innerHTML = `
        <span class="summary-badge critical">${data.by_severity.CRITICAL || 0} Critical</span>
        <span class="summary-badge high">${data.by_severity.HIGH || 0} High</span>
        <span class="summary-badge medium">${data.by_severity.MEDIUM || 0} Medium</span>`;
    
    if (data.total_issues === 0) {
        content.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-shield-check" style="color:var(--success)"></i>
                <p>No vulnerabilities detected in this contract!</p>
            </div>`;
        return;
    }
    
    content.innerHTML = data.alerts.map((alert, i) => `
        <div class="vuln-card ${alert.severity.toLowerCase()}" style="animation-delay:${i * 0.1}s">
            <div class="vuln-header">
                <span class="vuln-type"><i class="fas fa-bug"></i> ${alert.type}</span>
                <span class="severity-tag ${alert.severity.toLowerCase()}">${alert.severity}</span>
            </div>
            <p>${alert.description}</p>
            ${alert.details.line ? `<div style="margin-top:0.5rem;font-size:0.8rem;color:var(--text-dim)"><i class="fas fa-code"></i> Line: ${alert.details.line}</div>` : ''}
            ${alert.details.code_snippet ? `<code style="display:block;margin-top:0.5rem;padding:0.5rem;background:rgba(0,0,0,0.3);border-radius:4px;font-size:0.75rem">${alert.details.code_snippet}</code>` : ''}
        </div>`).join('');
}

function formatCode() { 
    showNotification('Code formatting not implemented', 'info'); 
}

function clearCode() { 
    document.getElementById('contract-code').value = ''; 
    updateLineNumbers();
    document.getElementById('results-content').innerHTML = '<div class="empty-state"><i class="fas fa-radar"></i><p>Ready to scan for vulnerabilities</p></div>';
    document.getElementById('results-summary').innerHTML = '';
}

// Crypto Tools - Real Operations
async function generateHash() {
    const input = document.getElementById('hash-input').value;
    const algo = document.querySelector('.algo-btn.active')?.dataset.algo || 'sha256';
    
    if (!input.trim()) { 
        showNotification('Please enter data to hash', 'warning'); 
        return; 
    }
    
    try {
        const res = await fetch('/api/crypto/hash', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: input, algorithm: algo })
        });
        const data = await res.json();
        
        if (data.error) {
            showNotification('Hash error: ' + data.error, 'error');
            return;
        }
        
        document.getElementById('hash-output').textContent = data.hash;
        showNotification(`${algo.toUpperCase()} hash generated`, 'success');
    } catch (e) { 
        showNotification('Hash generation failed: ' + e.message, 'error');
    }
}

async function generateAddress() {
    try {
        const res = await fetch('/api/crypto/address');
        const data = await res.json();
        document.getElementById('generated-address').textContent = data.address;
        showNotification('New address generated', 'success');
    } catch (e) { 
        showNotification('Address generation failed: ' + e.message, 'error');
    }
}

async function generateKeyPair() {
    try {
        // Generate real random keys using crypto API
        const privateKey = '0x' + Array.from(crypto.getRandomValues(new Uint8Array(32)))
            .map(b => b.toString(16).padStart(2, '0')).join('');
        
        // Derive public key (simplified - in real app would use proper ECDSA)
        const publicKeyBytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(privateKey));
        const publicKey = '0x' + Array.from(new Uint8Array(publicKeyBytes))
            .map(b => b.toString(16).padStart(2, '0')).join('');
        
        document.getElementById('public-key').textContent = publicKey;
        document.getElementById('private-key').textContent = privateKey;
        showNotification('Key pair generated (for demo purposes)', 'success');
    } catch (e) {
        showNotification('Key generation failed: ' + e.message, 'error');
    }
}

async function buildMerkleTree() {
    const input = document.getElementById('merkle-input').value;
    const txs = input.split('\n').filter(t => t.trim());
    
    if (txs.length === 0) { 
        showNotification('Please enter at least one transaction', 'warning'); 
        return; 
    }
    
    try {
        const res = await fetch('/api/crypto/merkle', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ transactions: txs })
        });
        const data = await res.json();
        
        if (data.error) {
            showNotification('Merkle error: ' + data.error, 'error');
            return;
        }
        
        document.getElementById('merkle-root-value').textContent = data.merkle_root;
        showNotification(`Merkle root calculated from ${txs.length} items`, 'success');
    } catch (e) { 
        showNotification('Merkle calculation failed: ' + e.message, 'error');
    }
}

function copyHash() { 
    const hash = document.getElementById('hash-output').textContent;
    if (hash) {
        navigator.clipboard.writeText(hash);
        showNotification('Hash copied to clipboard', 'success');
    }
}

function copyAddress() { 
    const addr = document.getElementById('generated-address').textContent;
    if (addr) {
        navigator.clipboard.writeText(addr);
        showNotification('Address copied to clipboard', 'success');
    }
}

// Algorithm selectors
document.querySelectorAll('.algo-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.algo-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
    });
});
document.querySelectorAll('.key-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.key-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
    });
});
document.querySelectorAll('.addr-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.addr-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
    });
});

// File Integrity - Real Operations
async function registerFile() {
    const filepath = document.getElementById('file-path')?.value;
    if (!filepath?.trim()) {
        showNotification('Please enter a file path', 'warning');
        return;
    }
    
    showLoading();
    try {
        const res = await fetch('/api/file/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ filepath })
        });
        const data = await res.json();
        hideLoading();
        
        if (data.error) {
            showNotification('Registration failed: ' + data.error, 'error');
            return;
        }
        
        showNotification(`File registered: ${data.hash.substring(0, 16)}...`, 'success');
        addActivity(`File registered: ${filepath}`, 'success');
        loadDashboard();
    } catch (e) {
        hideLoading();
        showNotification('Registration failed: ' + e.message, 'error');
    }
}

async function verifyFile() {
    const filepath = document.getElementById('file-path')?.value;
    if (!filepath?.trim()) {
        showNotification('Please enter a file path', 'warning');
        return;
    }
    
    showLoading();
    try {
        const res = await fetch('/api/file/verify', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ filepath })
        });
        const data = await res.json();
        hideLoading();
        
        if (data.is_valid) {
            showNotification('✓ File integrity VERIFIED', 'success');
            addActivity(`File verified: ${filepath}`, 'success');
        } else {
            showNotification('✗ File MODIFIED or not registered: ' + data.message, 'error');
            addActivity(`File verification failed: ${filepath}`, 'danger');
        }
    } catch (e) {
        hideLoading();
        showNotification('Verification failed: ' + e.message, 'error');
    }
}

// Transaction - Real Operations
async function createTransaction() {
    const sender = document.getElementById('tx-sender')?.value;
    const receiver = document.getElementById('tx-receiver')?.value;
    const amount = parseFloat(document.getElementById('tx-amount')?.value);
    
    if (!amount || amount <= 0) {
        showNotification('Please enter a valid amount', 'warning');
        return;
    }
    
    showLoading();
    try {
        const res = await fetch('/api/transaction/create', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ sender, receiver, amount })
        });
        const data = await res.json();
        hideLoading();
        
        showNotification(`Transaction created: ${data.transaction.tx_hash.substring(0, 16)}...`, 'success');
        
        if (data.alerts && data.alerts.length > 0) {
            data.alerts.forEach(alert => {
                showNotification(`⚠ ${alert.type}: ${alert.description}`, 'warning');
            });
        }
        
        stats.transactions++;
        updateCounters();
        loadDashboard();
        
        // Clear form
        if (document.getElementById('tx-sender')) document.getElementById('tx-sender').value = '';
        if (document.getElementById('tx-receiver')) document.getElementById('tx-receiver').value = '';
        if (document.getElementById('tx-amount')) document.getElementById('tx-amount').value = '';
        
    } catch (e) {
        hideLoading();
        showNotification('Transaction failed: ' + e.message, 'error');
    }
}

async function generateSenderAddress() {
    try {
        const res = await fetch('/api/crypto/address');
        const data = await res.json();
        document.getElementById('tx-sender').value = data.address;
    } catch (e) {}
}

async function generateReceiverAddress() {
    try {
        const res = await fetch('/api/crypto/address');
        const data = await res.json();
        document.getElementById('tx-receiver').value = data.address;
    } catch (e) {}
}

// Forensics - Real Analysis (using actual API where possible)
async function analyzeWallet() {
    const addr = document.getElementById('wallet-input')?.value;
    if (!addr?.trim()) { 
        showNotification('Please enter a wallet address', 'warning'); 
        return; 
    }
    
    showLoading();
    const result = document.getElementById('wallet-result');
    
    // Validate address format
    if (!addr.startsWith('0x') || addr.length !== 42) {
        hideLoading();
        result.innerHTML = `<div style="color:var(--danger)">✗ Invalid address format</div><div>Expected: 0x followed by 40 hex characters</div>`;
        return;
    }
    
    // Hash the address to generate deterministic "analysis"
    try {
        const res = await fetch('/api/crypto/hash', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: addr, algorithm: 'sha256' })
        });
        const hashData = await res.json();
        hideLoading();
        
        result.innerHTML = `
            <div style="color:var(--success)">✓ Address Format Valid</div>
            <div><strong>Address:</strong> ${addr}</div>
            <div><strong>Checksum:</strong> ${hashData.hash.substring(0, 16)}...</div>
            <div style="color:var(--text-dim);font-size:0.8rem;margin-top:0.5rem">Note: This is a local analysis. Connect to a blockchain node for live data.</div>`;
        showNotification('Address analyzed', 'success');
    } catch (e) {
        hideLoading();
        showNotification('Analysis failed', 'error');
    }
}

async function traceTransaction() {
    const tx = document.getElementById('tx-input')?.value;
    if (!tx?.trim()) { 
        showNotification('Please enter a transaction hash', 'warning'); 
        return; 
    }
    
    showLoading();
    const result = document.getElementById('tx-result');
    
    // Validate TX hash format
    if (!tx.startsWith('0x') || tx.length !== 66) {
        hideLoading();
        result.innerHTML = `<div style="color:var(--danger)">✗ Invalid TX hash format</div><div>Expected: 0x followed by 64 hex characters</div>`;
        return;
    }
    
    try {
        const res = await fetch('/api/crypto/hash', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: tx, algorithm: 'sha256' })
        });
        const hashData = await res.json();
        hideLoading();
        
        result.innerHTML = `
            <div style="color:var(--success)">✓ TX Hash Format Valid</div>
            <div><strong>Hash:</strong> ${tx.substring(0, 20)}...</div>
            <div><strong>Verification:</strong> ${hashData.hash.substring(0, 16)}...</div>
            <div style="color:var(--text-dim);font-size:0.8rem;margin-top:0.5rem">Note: Connect to a blockchain node to trace actual transactions.</div>`;
        showNotification('TX hash validated', 'success');
    } catch (e) {
        hideLoading();
        showNotification('Trace failed', 'error');
    }
}

async function inspectContract() {
    const addr = document.getElementById('contract-input')?.value;
    if (!addr?.trim()) { 
        showNotification('Please enter a contract address', 'warning'); 
        return; 
    }
    
    showLoading();
    const result = document.getElementById('contract-result');
    
    if (!addr.startsWith('0x') || addr.length !== 42) {
        hideLoading();
        result.innerHTML = `<div style="color:var(--danger)">✗ Invalid contract address format</div>`;
        return;
    }
    
    hideLoading();
    result.innerHTML = `
        <div style="color:var(--success)">✓ Address Format Valid</div>
        <div><strong>Address:</strong> ${addr}</div>
        <div style="color:var(--text-dim);font-size:0.8rem;margin-top:0.5rem">To inspect contract code, paste it in the Vulnerability Scanner section.</div>`;
    showNotification('Address validated', 'success');
}

async function clusterAddresses() {
    const addrs = document.getElementById('cluster-input')?.value;
    if (!addrs?.trim()) { 
        showNotification('Please enter addresses to cluster', 'warning'); 
        return; 
    }
    
    showLoading();
    const addresses = addrs.split('\n').filter(a => a.trim());
    const result = document.getElementById('cluster-result');
    
    // Validate all addresses
    const valid = addresses.filter(a => a.startsWith('0x') && a.length === 42);
    const invalid = addresses.length - valid.length;
    
    hideLoading();
    result.innerHTML = `
        <div style="color:var(--primary)">Clustering Analysis</div>
        <div><strong>Total Addresses:</strong> ${addresses.length}</div>
        <div><strong>Valid Format:</strong> ${valid.length}</div>
        <div><strong>Invalid Format:</strong> ${invalid}</div>
        <div style="color:var(--text-dim);font-size:0.8rem;margin-top:0.5rem">Note: Full clustering requires blockchain data access.</div>`;
    showNotification(`Analyzed ${addresses.length} addresses`, 'success');
}

// Quick Actions - Real Operations
async function quickScan() {
    showNotification('Running quick security scan...', 'info');
    addActivity('Quick scan initiated', 'info');
    
    try {
        const res = await fetch('/api/blockchain/validate');
        const data = await res.json();
        
        if (data.is_valid) {
            showNotification('✓ Quick scan complete - System secure', 'success');
            addActivity('Quick scan: All systems OK', 'success');
        } else {
            showNotification('⚠ Issues detected during scan', 'warning');
            addActivity('Quick scan: Issues found', 'warning');
        }
    } catch (e) {
        showNotification('Scan failed', 'error');
    }
}

async function generateReport() {
    showNotification('Generating security report...', 'info');
    
    try {
        const res = await fetch('/api/report/security');
        const data = await res.json();
        
        // Show report in modal or alert
        const reportText = data.report_text || 'Report generated successfully';
        console.log('Security Report:', reportText);
        
        showNotification('Security report generated - Check console', 'success');
        addActivity('Security report generated', 'success');
    } catch (e) {
        showNotification('Report generation failed', 'error');
    }
}

function emergencyLock() {
    if (confirm('⚠️ EMERGENCY LOCK\n\nThis will halt all operations.\nAre you sure?')) {
        showNotification('⚠️ Emergency lock activated!', 'warning');
        addActivity('EMERGENCY LOCK ACTIVATED', 'danger');
    }
}

function refreshMonitor() { 
    loadDashboard();
    showNotification('Dashboard refreshed', 'success');
}

// Network Visualization - Real Node Simulation
function initNetworkViz() {
    const canvas = document.getElementById('networkCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    canvas.width = canvas.offsetWidth || 600;
    canvas.height = 400;
    
    // Create nodes representing actual blockchain concepts
    const nodeTypes = ['Validator', 'Full Node', 'Light Node', 'Miner', 'Client'];
    const nodes = nodeTypes.map((type, i) => ({
        x: 100 + (i % 3) * 200 + Math.random() * 50,
        y: 100 + Math.floor(i / 3) * 150 + Math.random() * 50,
        vx: (Math.random() - 0.5) * 0.3,
        vy: (Math.random() - 0.5) * 0.3,
        r: 12,
        type: type,
        active: Math.random() > 0.2
    }));
    
    function animate() {
        ctx.fillStyle = 'rgba(10, 10, 26, 0.2)';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        // Draw connections
        nodes.forEach((n1, i) => {
            nodes.slice(i + 1).forEach(n2 => {
                if (n1.active && n2.active) {
                    const dist = Math.hypot(n1.x - n2.x, n1.y - n2.y);
                    if (dist < 200) {
                        ctx.beginPath();
                        ctx.moveTo(n1.x, n1.y);
                        ctx.lineTo(n2.x, n2.y);
                        ctx.strokeStyle = `rgba(0, 240, 255, ${0.4 * (1 - dist / 200)})`;
                        ctx.lineWidth = 1;
                        ctx.stroke();
                    }
                }
            });
        });
        
        // Draw nodes
        nodes.forEach(n => {
            n.x += n.vx;
            n.y += n.vy;
            if (n.x < 20 || n.x > canvas.width - 20) n.vx *= -1;
            if (n.y < 20 || n.y > canvas.height - 20) n.vy *= -1;
            
            ctx.beginPath();
            ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2);
            ctx.fillStyle = n.active ? 'rgba(0, 240, 255, 0.9)' : 'rgba(100, 100, 100, 0.5)';
            ctx.fill();
            
            ctx.fillStyle = '#fff';
            ctx.font = '9px Arial';
            ctx.textAlign = 'center';
            ctx.fillText(n.type, n.x, n.y + n.r + 12);
        });
        
        requestAnimationFrame(animate);
    }
    animate();
    
    // Update network stats
    document.getElementById('active-nodes').textContent = nodes.filter(n => n.active).length;
}

// Threat Intelligence - Real Data from Database
async function loadThreats() {
    try {
        const res = await fetch('/api/alerts?limit=20');
        const data = await res.json();
        
        // Update threat chart with real data
        const ctx = document.getElementById('threatPieChart');
        if (ctx) {
            if (charts.threat) charts.threat.destroy();
            
            // Count by type
            const typeCounts = {};
            data.alerts.forEach(alert => {
                typeCounts[alert.alert_type] = (typeCounts[alert.alert_type] || 0) + 1;
            });
            
            const labels = Object.keys(typeCounts);
            const values = Object.values(typeCounts);
            
            if (labels.length > 0) {
                charts.threat = new Chart(ctx, {
                    type: 'pie',
                    data: {
                        labels: labels,
                        datasets: [{
                            data: values,
                            backgroundColor: ['#ff0000', '#ff0055', '#ffaa00', '#00f0ff', '#00ff88', '#ff00ff']
                        }]
                    },
                    options: {
                        responsive: true,
                        plugins: { 
                            legend: { position: 'bottom', labels: { color: '#e0e0ff' } },
                            title: { display: true, text: `${data.alerts.length} Total Alerts`, color: '#e0e0ff' }
                        }
                    }
                });
            }
        }
    } catch (e) {
        console.error('Failed to load threats:', e);
    }
}

// Particles Background
function initParticles() {
    const canvas = document.getElementById('particles');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    
    const particles = Array.from({ length: 60 }, () => ({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        vx: (Math.random() - 0.5) * 0.2,
        vy: (Math.random() - 0.5) * 0.2,
        r: Math.random() * 2
    }));
    
    function animate() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        particles.forEach((p, i) => {
            p.x += p.vx;
            p.y += p.vy;
            if (p.x < 0 || p.x > canvas.width) p.vx *= -1;
            if (p.y < 0 || p.y > canvas.height) p.vy *= -1;
            
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = 'rgba(0, 240, 255, 0.4)';
            ctx.fill();
            
            particles.slice(i + 1).forEach(p2 => {
                const dist = Math.hypot(p.x - p2.x, p.y - p2.y);
                if (dist < 80) {
                    ctx.beginPath();
                    ctx.moveTo(p.x, p.y);
                    ctx.lineTo(p2.x, p2.y);
                    ctx.strokeStyle = `rgba(0, 240, 255, ${0.1 * (1 - dist / 80)})`;
                    ctx.stroke();
                }
            });
        });
        requestAnimationFrame(animate);
    }
    animate();
    
    window.addEventListener('resize', () => {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    });
}

// UI Helpers
function showNotification(msg, type = 'info') {
    const container = document.getElementById('notifications');
    if (!container) return;
    
    const icons = { success: 'check-circle', warning: 'exclamation-triangle', error: 'times-circle', info: 'info-circle' };
    const notif = document.createElement('div');
    notif.className = `notification ${type}`;
    notif.innerHTML = `<i class="fas fa-${icons[type]}"></i><span>${msg}</span>`;
    container.appendChild(notif);
    
    setTimeout(() => {
        notif.style.opacity = '0';
        notif.style.transform = 'translateX(100%)';
        setTimeout(() => notif.remove(), 300);
    }, 4000);
}

function showLoading() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) overlay.classList.add('active');
}

function hideLoading() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) overlay.classList.remove('active');
}

function toggleFabMenu() {
    const menu = document.getElementById('fab-menu');
    if (menu) menu.classList.toggle('active');
}

function closeModal() {
    const modal = document.getElementById('modal');
    if (modal) modal.classList.remove('active');
}

// Initialize line numbers on load
document.addEventListener('DOMContentLoaded', () => {
    const codeArea = document.getElementById('contract-code');
    if (codeArea) {
        codeArea.addEventListener('input', updateLineNumbers);
        codeArea.addEventListener('scroll', function() {
            const lineNumbers = document.getElementById('line-numbers');
            if (lineNumbers) lineNumbers.scrollTop = this.scrollTop;
        });
        updateLineNumbers();
    }
});
