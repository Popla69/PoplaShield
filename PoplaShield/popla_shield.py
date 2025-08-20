#!/usr/bin/env python3
"""
PoplaShield - Adaptive Evolutionary Defense System
A cybersecurity shield that learns and evolves with every attack attempt
"""

import json
import time
import hashlib
import logging
import threading
from datetime import datetime
from collections import defaultdict, deque
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Tuple
import pickle
import os

@dataclass
class AttackSignature:
    """Represents an attack pattern signature"""
    attack_type: str
    source_ip: str
    target_port: int
    payload_hash: str
    timestamp: datetime
    severity: int
    blocked: bool = False
    
@dataclass
class DefenseEvolution:
    """Tracks how defenses evolve"""
    rule_id: str
    attack_type: str
    success_rate: float
    adaptation_count: int
    last_updated: datetime
    effectiveness_score: float

class ThreatIntelligence:
    """Advanced threat intelligence and pattern recognition"""
    
    def __init__(self):
        self.attack_patterns = defaultdict(list)
        self.ip_reputation = defaultdict(int)
        self.payload_signatures = {}
        self.behavioral_patterns = defaultdict(list)
        
    def analyze_attack(self, signature: AttackSignature) -> Dict:
        """Analyze attack and extract intelligence"""
        analysis = {
            'threat_level': self._calculate_threat_level(signature),
            'attack_family': self._identify_attack_family(signature),
            'source_reputation': self.ip_reputation.get(signature.source_ip, 0),
            'payload_classification': self._classify_payload(signature.payload_hash),
            'timing_analysis': self._analyze_timing_patterns(signature)
        }
        
        # Update threat intelligence
        self.attack_patterns[signature.attack_type].append(signature)
        self.ip_reputation[signature.source_ip] += signature.severity
        
        return analysis
    
    def _calculate_threat_level(self, signature: AttackSignature) -> int:
        """Calculate threat level (1-10)"""
        base_threat = signature.severity
        ip_modifier = min(self.ip_reputation.get(signature.source_ip, 0) / 10, 3)
        return min(10, int(base_threat + ip_modifier))
    
    def _identify_attack_family(self, signature: AttackSignature) -> str:
        """Identify attack family based on patterns"""
        common_families = {
            'bruteforce': ['ssh', 'ftp', 'rdp', 'login'],
            'injection': ['sql', 'xss', 'command', 'ldap'],
            'dos': ['flood', 'amplification', 'slowloris'],
            'malware': ['trojan', 'virus', 'worm', 'ransomware'],
            'reconnaissance': ['scan', 'enum', 'probe']
        }
        
        attack_lower = signature.attack_type.lower()
        for family, keywords in common_families.items():
            if any(keyword in attack_lower for keyword in keywords):
                return family
        return 'unknown'
    
    def _classify_payload(self, payload_hash: str) -> str:
        """Classify payload based on hash signatures"""
        if payload_hash in self.payload_signatures:
            return self.payload_signatures[payload_hash]
        
        # Simple classification - in real implementation would use ML
        classifications = ['malicious', 'suspicious', 'unknown', 'benign']
        # Simplified classification based on hash characteristics
        hash_int = int(payload_hash[:8], 16) if payload_hash else 0
        return classifications[hash_int % len(classifications)]
    
    def _analyze_timing_patterns(self, signature: AttackSignature) -> Dict:
        """Analyze timing patterns for behavioral detection"""
        return {
            'hour_of_day': signature.timestamp.hour,
            'day_of_week': signature.timestamp.weekday(),
            'is_peak_hours': 9 <= signature.timestamp.hour <= 17
        }

class AdaptiveDefenseEngine:
    """Core adaptive defense engine that evolves with each attack"""
    
    def __init__(self, learning_rate: float = 0.1):
        self.learning_rate = learning_rate
        self.defense_rules = {}
        self.evolution_history = []
        self.blocked_attacks = 0
        self.total_attacks = 0
        self.threat_intel = ThreatIntelligence()
        
    def process_attack(self, signature: AttackSignature) -> bool:
        """Process an incoming attack and evolve defenses"""
        self.total_attacks += 1
        
        # Analyze the attack
        analysis = self.threat_intel.analyze_attack(signature)
        
        # Check existing defenses
        blocked = self._check_defenses(signature, analysis)
        
        if blocked:
            self.blocked_attacks += 1
            signature.blocked = True
            logging.info(f"✅ Blocked {signature.attack_type} from {signature.source_ip}")
        else:
            logging.warning(f"⚠️  Attack {signature.attack_type} from {signature.source_ip} bypassed defenses")
        
        # Evolve defenses based on this attack
        self._evolve_defenses(signature, analysis, blocked)
        
        return blocked
    
    def _check_defenses(self, signature: AttackSignature, analysis: Dict) -> bool:
        """Check if current defenses can block the attack"""
        defense_score = 0
        
        # IP reputation check
        if analysis['source_reputation'] > 50:
            defense_score += 40
        
        # Threat level check
        if analysis['threat_level'] > 7:
            defense_score += 30
        
        # Attack family specific defenses
        family_rules = self.defense_rules.get(analysis['attack_family'], {})
        if family_rules:
            defense_score += family_rules.get('effectiveness_score', 0)
        
        # Payload classification check
        if analysis['payload_classification'] == 'malicious':
            defense_score += 25
        
        return defense_score >= 50  # Block if defense score >= 50
    
    def _evolve_defenses(self, signature: AttackSignature, analysis: Dict, was_blocked: bool):
        """Evolve defense mechanisms based on attack outcome"""
        attack_family = analysis['attack_family']
        
        # Create or update defense rule for this attack family
        if attack_family not in self.defense_rules:
            self.defense_rules[attack_family] = {
                'effectiveness_score': 20,
                'adaptation_count': 0,
                'success_rate': 0.0,
                'last_updated': datetime.now()
            }
        
        rule = self.defense_rules[attack_family]
        rule['adaptation_count'] += 1
        rule['last_updated'] = datetime.now()
        
        # Adapt based on success/failure
        if was_blocked:
            # Successful defense - slight improvement
            rule['effectiveness_score'] = min(100, rule['effectiveness_score'] + self.learning_rate * 5)
            rule['success_rate'] = min(1.0, rule['success_rate'] + self.learning_rate)
        else:
            # Failed defense - significant adaptation
            rule['effectiveness_score'] = min(100, rule['effectiveness_score'] + self.learning_rate * 20)
            rule['success_rate'] = max(0.0, rule['success_rate'] - self.learning_rate * 0.5)
        
        # Create evolution record
        evolution = DefenseEvolution(
            rule_id=f"{attack_family}_{rule['adaptation_count']}",
            attack_type=signature.attack_type,
            success_rate=rule['success_rate'],
            adaptation_count=rule['adaptation_count'],
            last_updated=datetime.now(),
            effectiveness_score=rule['effectiveness_score']
        )
        
        self.evolution_history.append(evolution)
        
        logging.info(f"🧬 Defense evolved for {attack_family}: effectiveness={rule['effectiveness_score']:.1f}%")
    
    def get_defense_stats(self) -> Dict:
        """Get current defense statistics"""
        success_rate = (self.blocked_attacks / self.total_attacks) * 100 if self.total_attacks > 0 else 0
        
        return {
            'total_attacks': self.total_attacks,
            'blocked_attacks': self.blocked_attacks,
            'success_rate': round(success_rate, 2),
            'active_rules': len(self.defense_rules),
            'evolution_count': len(self.evolution_history),
            'threat_families': list(self.defense_rules.keys())
        }
    
    def save_state(self, filename: str = "defense_state.pkl"):
        """Save the current state of the defense system"""
        state = {
            'defense_rules': self.defense_rules,
            'evolution_history': self.evolution_history,
            'blocked_attacks': self.blocked_attacks,
            'total_attacks': self.total_attacks,
            'threat_intel': self.threat_intel
        }
        
        with open(filename, 'wb') as f:
            pickle.dump(state, f)
        
        logging.info(f"💾 Defense state saved to {filename}")
    
    def load_state(self, filename: str = "defense_state.pkl"):
        """Load previously saved defense state"""
        if os.path.exists(filename):
            with open(filename, 'rb') as f:
                state = pickle.load(f)
            
            self.defense_rules = state['defense_rules']
            self.evolution_history = state['evolution_history']
            self.blocked_attacks = state['blocked_attacks']
            self.total_attacks = state['total_attacks']
            self.threat_intel = state['threat_intel']
            
            logging.info(f"📂 Defense state loaded from {filename}")

class PoplaShieldMonitor:
    """Real-time monitoring and alerting system"""
    
    def __init__(self, defense_engine: AdaptiveDefenseEngine):
        self.defense_engine = defense_engine
        self.attack_history = deque(maxlen=1000)
        self.running = False
        
    def start_monitoring(self):
        """Start real-time monitoring"""
        self.running = True
        monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        monitor_thread.start()
        logging.info("🔍 PoplaShield monitoring started")
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.running = False
        logging.info("⏹️  PoplaShield monitoring stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.running:
            try:
                stats = self.defense_engine.get_defense_stats()
                
                # Log periodic stats
                if stats['total_attacks'] % 10 == 0 and stats['total_attacks'] > 0:
                    self._log_stats(stats)
                
                time.sleep(1)  # Check every second
                
            except Exception as e:
                logging.error(f"Monitoring error: {e}")
    
    def _log_stats(self, stats: Dict):
        """Log current statistics"""
        logging.info(f"📊 Stats: {stats['blocked_attacks']}/{stats['total_attacks']} blocked "
                    f"({stats['success_rate']}% success) | "
                    f"{stats['active_rules']} active rules | "
                    f"{stats['evolution_count']} evolutions")

class PoplaShield:
    """Main PoplaShield system orchestrator"""
    
    def __init__(self, config_file: str = "shield_config.json"):
        self.config = self._load_config(config_file)
        self.defense_engine = AdaptiveDefenseEngine(
            learning_rate=self.config.get('learning_rate', 0.1)
        )
        self.monitor = PoplaShieldMonitor(self.defense_engine)
        self.setup_logging()
        
        # Try to load previous state
        self.defense_engine.load_state()
    
    def _load_config(self, config_file: str) -> Dict:
        """Load configuration"""
        default_config = {
            'learning_rate': 0.1,
            'log_level': 'INFO',
            'save_state_interval': 60,
            'max_attack_history': 1000
        }
        
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    loaded_config = json.load(f)
                default_config.update(loaded_config)
            except Exception as e:
                logging.warning(f"Failed to load config: {e}")
        
        return default_config
    
    def setup_logging(self):
        """Setup logging configuration"""
        log_level = getattr(logging, self.config.get('log_level', 'INFO'))
        
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s | %(levelname)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    
    def simulate_attack(self, attack_type: str, source_ip: str, target_port: int, 
                       severity: int = 5, payload: str = "") -> bool:
        """Simulate an attack for training purposes"""
        payload_hash = hashlib.md5(payload.encode()).hexdigest() if payload else ""
        
        signature = AttackSignature(
            attack_type=attack_type,
            source_ip=source_ip,
            target_port=target_port,
            payload_hash=payload_hash,
            timestamp=datetime.now(),
            severity=severity
        )
        
        return self.defense_engine.process_attack(signature)
    
    def start_shield(self):
        """Start the PoplaShield defense system"""
        logging.info("🛡️  PoplaShield Starting...")
        logging.info("🧬 Adaptive Evolution Engine: ACTIVE")
        logging.info("🤖 Threat Intelligence: ACTIVE")
        logging.info("📡 Real-time Monitoring: ACTIVE")
        
        self.monitor.start_monitoring()
        
        # Auto-save state periodically
        def auto_save():
            while True:
                time.sleep(self.config.get('save_state_interval', 60))
                self.defense_engine.save_state()
        
        save_thread = threading.Thread(target=auto_save, daemon=True)
        save_thread.start()
        
        return self
    
    def get_shield_status(self) -> Dict:
        """Get current shield status"""
        stats = self.defense_engine.get_defense_stats()
        
        return {
            'status': 'ACTIVE',
            'uptime': datetime.now().isoformat(),
            'defense_stats': stats,
            'configuration': self.config,
            'evolution_enabled': True,
            'threat_intelligence': True
        }

if __name__ == "__main__":
    # Example usage
    shield = PoplaShield()
    shield.start_shield()
    
    print("🛡️  PoplaShield Adaptive Defense System")
    print("="*50)
    print("System Status: ACTIVE")
    print("Evolution Engine: ONLINE")
    print("Threat Intelligence: ONLINE")
    print("="*50)
