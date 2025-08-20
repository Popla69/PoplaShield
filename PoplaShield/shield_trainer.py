#!/usr/bin/env python3
"""
PoplaShield Training System
Simulates various attacks to train the adaptive defense system
"""

import random
import time
import threading
from datetime import datetime, timedelta
from popla_shield import PoplaShield, AttackSignature
import logging

class AttackSimulator:
    """Simulates various types of cyber attacks for training"""
    
    def __init__(self):
        self.attack_scenarios = {
            'bruteforce_ssh': {
                'ports': [22, 2222],
                'severity_range': (6, 9),
                'payloads': ['ssh_login_attempt', 'password_spray', 'credential_stuffing']
            },
            'sql_injection': {
                'ports': [80, 443, 3306, 1433],
                'severity_range': (7, 10),
                'payloads': ["' OR 1=1--", "UNION SELECT", "'; DROP TABLE"]
            },
            'port_scan': {
                'ports': list(range(20, 65535, 100)),
                'severity_range': (3, 6),
                'payloads': ['nmap_scan', 'stealth_scan', 'syn_scan']
            },
            'dos_flood': {
                'ports': [80, 443, 25, 53],
                'severity_range': (8, 10),
                'payloads': ['http_flood', 'syn_flood', 'udp_flood']
            },
            'malware_beacon': {
                'ports': [443, 8080, 53],
                'severity_range': (9, 10),
                'payloads': ['c2_beacon', 'data_exfil', 'backdoor_comm']
            },
            'xss_attempt': {
                'ports': [80, 443, 8080],
                'severity_range': (5, 8),
                'payloads': ['<script>alert(1)</script>', 'javascript:void(0)', 'onload=alert(1)']
            },
            'reconnaissance_scan': {
                'ports': [80, 443, 21, 22, 23, 25, 53, 110, 995, 993],
                'severity_range': (2, 5),
                'payloads': ['version_detection', 'service_enum', 'banner_grab']
            },
            'command_injection': {
                'ports': [80, 443, 22],
                'severity_range': (8, 10),
                'payloads': ['; cat /etc/passwd', '| whoami', '&& id']
            },
            'ldap_injection': {
                'ports': [389, 636, 3268],
                'severity_range': (7, 9),
                'payloads': ['*)(&', '*)(objectClass=*', '*))(|(objectClass=*']
            },
            'ransomware_activity': {
                'ports': [445, 139, 80, 443],
                'severity_range': (10, 10),
                'payloads': ['file_encrypt', 'shadow_copy_delete', 'ransom_note']
            }
        }
        
        # Simulate realistic IP addresses
        self.attacker_ips = [
            f"192.168.{random.randint(1,254)}.{random.randint(1,254)}" for _ in range(20)
        ] + [
            f"10.0.{random.randint(1,254)}.{random.randint(1,254)}" for _ in range(15)
        ] + [
            f"172.16.{random.randint(1,254)}.{random.randint(1,254)}" for _ in range(10)
        ] + [
            # Some "malicious" external IPs
            "203.0.113.42", "198.51.100.23", "192.0.2.100",
            "185.220.101.42", "94.102.49.190", "77.247.181.165"
        ]
    
    def generate_attack(self) -> dict:
        """Generate a random attack scenario"""
        attack_type = random.choice(list(self.attack_scenarios.keys()))
        scenario = self.attack_scenarios[attack_type]
        
        return {
            'attack_type': attack_type,
            'source_ip': random.choice(self.attacker_ips),
            'target_port': random.choice(scenario['ports']),
            'severity': random.randint(*scenario['severity_range']),
            'payload': random.choice(scenario['payloads'])
        }
    
    def generate_attack_wave(self, count: int = 10) -> list:
        """Generate a wave of coordinated attacks"""
        # Sometimes attacks come from same IP (coordinated attack)
        if random.random() < 0.3:  # 30% chance of coordinated attack
            source_ip = random.choice(self.attacker_ips)
            attacks = []
            for _ in range(count):
                attack = self.generate_attack()
                attack['source_ip'] = source_ip  # Same source
                attacks.append(attack)
            return attacks
        else:
            return [self.generate_attack() for _ in range(count)]

class ShieldTrainer:
    """Trains the PoplaShield system using simulated attacks"""
    
    def __init__(self, shield: PoplaShield):
        self.shield = shield
        self.simulator = AttackSimulator()
        self.training_active = False
        self.training_stats = {
            'total_simulated_attacks': 0,
            'blocked_attacks': 0,
            'successful_attacks': 0,
            'training_start_time': None,
            'attack_types_seen': set(),
            'evolution_milestones': []
        }
    
    def start_training(self, duration_minutes: int = 5, attack_frequency: float = 2.0):
        """
        Start training the shield with simulated attacks
        
        Args:
            duration_minutes: How long to run training
            attack_frequency: Average attacks per second
        """
        if self.training_active:
            logging.warning("Training already in progress!")
            return
        
        self.training_active = True
        self.training_stats['training_start_time'] = datetime.now()
        
        logging.info(f"🎯 Starting PoplaShield Training Session")
        logging.info(f"⏱️  Duration: {duration_minutes} minutes")
        logging.info(f"🔥 Attack Frequency: {attack_frequency} attacks/second")
        logging.info("="*60)
        
        # Start training thread
        training_thread = threading.Thread(
            target=self._training_loop,
            args=(duration_minutes * 60, attack_frequency),
            daemon=True
        )
        training_thread.start()
        
        # Start progress monitoring
        monitor_thread = threading.Thread(
            target=self._monitor_training_progress,
            daemon=True
        )
        monitor_thread.start()
        
        return training_thread
    
    def _training_loop(self, duration_seconds: int, attack_frequency: float):
        """Main training loop"""
        end_time = datetime.now() + timedelta(seconds=duration_seconds)
        attack_interval = 1.0 / attack_frequency
        
        while datetime.now() < end_time and self.training_active:
            try:
                # Generate attack wave (1-5 attacks)
                wave_size = random.randint(1, 5)
                attacks = self.simulator.generate_attack_wave(wave_size)
                
                for attack_data in attacks:
                    if datetime.now() >= end_time:
                        break
                    
                    # Simulate the attack
                    blocked = self.shield.simulate_attack(
                        attack_type=attack_data['attack_type'],
                        source_ip=attack_data['source_ip'],
                        target_port=attack_data['target_port'],
                        severity=attack_data['severity'],
                        payload=attack_data['payload']
                    )
                    
                    # Update training stats
                    self.training_stats['total_simulated_attacks'] += 1
                    self.training_stats['attack_types_seen'].add(attack_data['attack_type'])
                    
                    if blocked:
                        self.training_stats['blocked_attacks'] += 1
                    else:
                        self.training_stats['successful_attacks'] += 1
                    
                    # Small delay between individual attacks in a wave
                    time.sleep(random.uniform(0.1, 0.3))
                
                # Wait before next attack wave
                time.sleep(random.uniform(attack_interval * 0.5, attack_interval * 1.5))
                
            except Exception as e:
                logging.error(f"Training loop error: {e}")
                time.sleep(1)
        
        self.training_active = False
        self._log_final_results()
    
    def _monitor_training_progress(self):
        """Monitor and report training progress"""
        last_report_time = datetime.now()
        last_attack_count = 0
        
        while self.training_active:
            try:
                current_time = datetime.now()
                
                # Report progress every 30 seconds
                if (current_time - last_report_time).seconds >= 30:
                    current_attacks = self.training_stats['total_simulated_attacks']
                    attacks_since_last = current_attacks - last_attack_count
                    
                    shield_stats = self.shield.defense_engine.get_defense_stats()
                    
                    logging.info(f"📈 Training Progress:")
                    logging.info(f"   └─ Attacks Simulated: {current_attacks}")
                    logging.info(f"   └─ Recent Activity: {attacks_since_last} attacks in 30s")
                    logging.info(f"   └─ Defense Success: {shield_stats['success_rate']}%")
                    logging.info(f"   └─ Active Rules: {shield_stats['active_rules']}")
                    logging.info(f"   └─ Evolutions: {shield_stats['evolution_count']}")
                    
                    last_report_time = current_time
                    last_attack_count = current_attacks
                
                time.sleep(5)  # Check every 5 seconds
                
            except Exception as e:
                logging.error(f"Progress monitoring error: {e}")
                time.sleep(5)
    
    def _log_final_results(self):
        """Log final training results"""
        duration = datetime.now() - self.training_stats['training_start_time']
        shield_stats = self.shield.defense_engine.get_defense_stats()
        
        success_rate = (self.training_stats['blocked_attacks'] / 
                       max(1, self.training_stats['total_simulated_attacks'])) * 100
        
        logging.info("="*60)
        logging.info("🎓 POPLASHIELD TRAINING COMPLETED")
        logging.info("="*60)
        logging.info(f"⏱️  Training Duration: {duration}")
        logging.info(f"🎯 Total Attacks Simulated: {self.training_stats['total_simulated_attacks']}")
        logging.info(f"🛡️  Attacks Blocked: {self.training_stats['blocked_attacks']}")
        logging.info(f"⚠️  Attacks Successful: {self.training_stats['successful_attacks']}")
        logging.info(f"📊 Overall Success Rate: {success_rate:.1f}%")
        logging.info(f"🧬 Total Evolutions: {shield_stats['evolution_count']}")
        logging.info(f"📝 Defense Rules Created: {shield_stats['active_rules']}")
        logging.info(f"🔍 Attack Types Encountered: {len(self.training_stats['attack_types_seen'])}")
        logging.info("="*60)
        
        # Log attack types seen
        logging.info("🎯 Attack Types Encountered:")
        for attack_type in sorted(self.training_stats['attack_types_seen']):
            logging.info(f"   └─ {attack_type}")
        
        # Log current defense effectiveness by attack family
        logging.info("🛡️  Current Defense Effectiveness:")
        for family, rules in shield_stats.items():
            if isinstance(rules, dict) and 'effectiveness_score' in rules:
                logging.info(f"   └─ {family}: {rules['effectiveness_score']:.1f}%")
    
    def stop_training(self):
        """Manually stop training"""
        if self.training_active:
            logging.info("🛑 Stopping training...")
            self.training_active = False
    
    def get_training_stats(self) -> dict:
        """Get current training statistics"""
        return self.training_stats.copy()

class AdversarialTrainer:
    """Advanced adversarial training to test shield against sophisticated attacks"""
    
    def __init__(self, shield: PoplaShield):
        self.shield = shield
        self.simulator = AttackSimulator()
    
    def run_adversarial_training(self, rounds: int = 10):
        """Run adversarial training with increasingly sophisticated attacks"""
        logging.info(f"🥊 Starting Adversarial Training - {rounds} rounds")
        
        for round_num in range(1, rounds + 1):
            logging.info(f"🔄 Adversarial Round {round_num}/{rounds}")
            
            # Analyze current weaknesses
            shield_stats = self.shield.defense_engine.get_defense_stats()
            weakest_families = self._find_weakest_defenses()
            
            # Generate targeted attacks against weak points
            targeted_attacks = self._generate_targeted_attacks(weakest_families, count=20)
            
            blocked_count = 0
            for attack_data in targeted_attacks:
                blocked = self.shield.simulate_attack(**attack_data)
                if blocked:
                    blocked_count += 1
                
                time.sleep(0.1)  # Brief pause
            
            success_rate = (blocked_count / len(targeted_attacks)) * 100
            logging.info(f"   └─ Round {round_num} Success Rate: {success_rate:.1f}%")
            
            time.sleep(2)  # Pause between rounds
    
    def _find_weakest_defenses(self) -> list:
        """Identify the weakest defense areas"""
        rules = self.shield.defense_engine.defense_rules
        
        if not rules:
            return ['bruteforce', 'injection', 'dos']  # Default weak areas
        
        # Sort by effectiveness score (ascending)
        sorted_rules = sorted(rules.items(), key=lambda x: x[1].get('effectiveness_score', 0))
        
        # Return bottom 3 or all if less than 3
        return [rule[0] for rule in sorted_rules[:3]]
    
    def _generate_targeted_attacks(self, target_families: list, count: int = 20) -> list:
        """Generate attacks targeting specific defense families"""
        attacks = []
        
        for _ in range(count):
            # Choose a target family
            target_family = random.choice(target_families) if target_families else 'bruteforce'
            
            # Find attack types in this family
            family_attacks = [
                attack_type for attack_type, scenario in self.simulator.attack_scenarios.items()
                if target_family in attack_type.lower()
            ]
            
            if family_attacks:
                attack_type = random.choice(family_attacks)
                scenario = self.simulator.attack_scenarios[attack_type]
                
                attacks.append({
                    'attack_type': attack_type,
                    'source_ip': random.choice(self.simulator.attacker_ips),
                    'target_port': random.choice(scenario['ports']),
                    'severity': random.randint(*scenario['severity_range']),
                    'payload': random.choice(scenario['payloads'])
                })
        
        return attacks

if __name__ == "__main__":
    # Demo training session
    print("🛡️  PoplaShield Training System")
    print("="*50)
    
    # Initialize shield
    shield = PoplaShield()
    shield.start_shield()
    
    # Start training
    trainer = ShieldTrainer(shield)
    
    print("🎯 Starting 5-minute intensive training session...")
    print("🔥 Simulating realistic cyber attacks...")
    
    training_thread = trainer.start_training(
        duration_minutes=5,
        attack_frequency=3.0  # 3 attacks per second
    )
    
    # Wait for training to complete
    training_thread.join()
    
    print("\n🎓 Training completed! Shield has evolved and adapted.")
    print("💾 Defense patterns have been saved for future use.")
