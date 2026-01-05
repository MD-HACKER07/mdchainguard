// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * EDUCATIONAL EXAMPLE: Vulnerable Smart Contract
 * This contract contains INTENTIONAL vulnerabilities for testing purposes
 * DO NOT USE IN PRODUCTION
 */

contract VulnerableBank {
    mapping(address => uint256) public balances;
    address public owner;
    
    // Vulnerability: Missing access control on constructor
    constructor() {
        owner = msg.sender;
    }
    
    // Vulnerability: Reentrancy attack vector
    function withdraw(uint256 amount) public {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        
        // VULNERABLE: External call before state change
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
        
        // State change after external call - REENTRANCY RISK
        balances[msg.sender] -= amount;
    }
    
    // Vulnerability: Integer overflow (if not using Solidity 0.8+)
    function deposit() public payable {
        // VULNERABLE: Potential overflow without SafeMath
        balances[msg.sender] += msg.value;
    }
    
    // Vulnerability: tx.origin for authentication
    function transferOwnership(address newOwner) public {
        // VULNERABLE: Using tx.origin instead of msg.sender
        require(tx.origin == owner, "Not owner");
        owner = newOwner;
    }
    
    // Vulnerability: Timestamp dependence
    function timeLock() public view returns (bool) {
        // VULNERABLE: Using block.timestamp for critical logic
        if (block.timestamp % 2 == 0) {
            return true;
        }
        return false;
    }
    
    // Vulnerability: Unchecked external call
    function sendFunds(address payable recipient, uint256 amount) public {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        
        // VULNERABLE: Unchecked call return value
        recipient.call{value: amount}("");
        balances[msg.sender] -= amount;
    }
    
    // Vulnerability: Public function without access control
    function emergencyWithdraw() public {
        // VULNERABLE: Anyone can call this
        payable(msg.sender).transfer(address(this).balance);
    }
    
    // Vulnerability: Delegatecall to user-supplied address
    function execute(address target, bytes memory data) public {
        // VULNERABLE: Delegatecall with user input
        (bool success, ) = target.delegatecall(data);
        require(success, "Delegatecall failed");
    }
    
    // Vulnerability: Selfdestruct without proper access control
    function destroy() public {
        // VULNERABLE: Missing onlyOwner modifier
        selfdestruct(payable(owner));
    }
    
    // Vulnerability: Uninitialized storage pointer
    struct User {
        uint256 balance;
        bool active;
    }
    
    function createUser() public {
        // VULNERABLE: Uninitialized storage pointer in older Solidity
        User storage user;
        user.balance = 100;
        user.active = true;
    }
    
    // Vulnerability: DoS with block gas limit
    address[] public users;
    
    function addUser(address user) public {
        users.push(user);
    }
    
    function payAllUsers() public {
        // VULNERABLE: Unbounded loop can exceed gas limit
        for (uint256 i = 0; i < users.length; i++) {
            payable(users[i]).transfer(1 ether);
        }
    }
    
    // Vulnerability: Front-running opportunity
    function buyToken(uint256 price) public payable {
        // VULNERABLE: Price can be front-run
        require(msg.value >= price, "Insufficient payment");
        // Token transfer logic
    }
    
    // Additional vulnerability: Unchecked send
    function unsafeSend(address payable recipient) public {
        // VULNERABLE: send() return value not checked
        recipient.send(1 ether);
    }
    
    receive() external payable {
        balances[msg.sender] += msg.value;
    }
}

/**
 * EXPECTED VULNERABILITIES TO BE DETECTED:
 * 1. Reentrancy in withdraw()
 * 2. Integer overflow in deposit() (pre-0.8.0)
 * 3. tx.origin usage in transferOwnership()
 * 4. Timestamp dependence in timeLock()
 * 5. Unchecked call in sendFunds()
 * 6. Missing access control in emergencyWithdraw()
 * 7. Dangerous delegatecall in execute()
 * 8. Unprotected selfdestruct in destroy()
 * 9. DoS vulnerability in payAllUsers()
 * 10. Front-running in buyToken()
 */
