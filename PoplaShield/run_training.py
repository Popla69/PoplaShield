#!/usr/bin/env python3
"""
PoplaShield Training Runner
Starts the adaptive defense system and runs intensive training
"""

import sys
import time
from popla_shield import PoplaShield
from shield_trainer import ShieldTrainer, AdversarialTrainer
import logging

def main():
    """Main training execution"""
    print("🛡️" + "="*58 + "🛡️")
    print("🛡️  PoplaShield - Adaptive Evolutionary Defense System  🛡️")
    print("🛡️" + "="*58 + "🛡️")
    print("")
    print("🧬 Features:")
    print("   └─ Evolves with every attack attempt")
    print("   └─ Learns from both failures and successes")
    print("   └─ Adapts defense strategies dynamically")
    print("   └─ Builds threat intelligence over time")
    print("   └─ Saves learned patterns for future use")
    print("")
    
    try:
        # Initialize the shield system
        print("🚀 Initializing PoplaShield...")
        shield = PoplaShield()
        shield.start_shield()
        time.sleep(2)  # Let the system initialize
        
        print("✅ PoplaShield is now ACTIVE and monitoring")
        print("")
        
        # Initialize trainer
        trainer = ShieldTrainer(shield)
        
        # Start 5-minute intensive training
        print("🎯 STARTING INTENSIVE TRAINING SESSION")
        print("⏱️  Duration: 5 minutes")
        print("🔥 Attack Frequency: High intensity (2-3 attacks/second)")
        print("🎭 Attack Types: 10+ different attack families")
        print("")
        print("🧬 The shield will EVOLVE with every attack:")
        print("   └─ Failed defenses → Major adaptations")
        print("   └─ Successful blocks → Minor improvements")
        print("   └─ Pattern recognition → Smarter blocking")
        print("   └─ Threat intelligence → Better predictions")
        print("")
        print("📡 Training starting in 3 seconds...")
        
        for i in range(3, 0, -1):
            print(f"   {i}...")
            time.sleep(1)
        
        print("🚨 TRAINING ACTIVE - SHIELD LEARNING IN PROGRESS")
        print("="*60)
        
        # Start the training session
        training_thread = trainer.start_training(
            duration_minutes=5,
            attack_frequency=2.5  # 2.5 attacks per second
        )
        
        # Wait for training to complete
        training_thread.join()
        
        print("\n" + "="*60)
        print("🎓 TRAINING SESSION COMPLETED!")
        print("="*60)
        
        # Get final statistics
        shield_stats = shield.defense_engine.get_defense_stats()
        training_stats = trainer.get_training_stats()
        
        print(f"\n📊 FINAL EVOLUTION RESULTS:")
        print(f"   🎯 Total Attacks Processed: {shield_stats['total_attacks']}")
        print(f"   🛡️  Successfully Blocked: {shield_stats['blocked_attacks']}")
        print(f"   📈 Defense Success Rate: {shield_stats['success_rate']}%")
        print(f"   🧬 Evolution Events: {shield_stats['evolution_count']}")
        print(f"   📝 Active Defense Rules: {shield_stats['active_rules']}")
        print(f"   🔍 Threat Families Learned: {len(shield_stats['threat_families'])}")
        
        if shield_stats['threat_families']:
            print(f"\n🛡️  Defense Capabilities Developed:")
            for family in shield_stats['threat_families']:
                effectiveness = shield.defense_engine.defense_rules[family]['effectiveness_score']
                print(f"   └─ {family.title()}: {effectiveness:.1f}% effective")
        
        print(f"\n💾 All learned patterns saved to defense_state.pkl")
        print(f"🔄 Next time the shield starts, it will remember everything!")
        
        # Optional: Run adversarial training
        print(f"\n🥊 Would you like to run adversarial training?")
        print("   This tests the shield against targeted attacks on weak points...")
        response = input("   Run adversarial training? (y/n): ").lower().strip()
        
        if response == 'y':
            print("\n🥊 Starting Adversarial Training...")
            adversarial_trainer = AdversarialTrainer(shield)
            adversarial_trainer.run_adversarial_training(rounds=5)
            
            final_stats = shield.defense_engine.get_defense_stats()
            print(f"\n🥊 Adversarial Training Complete!")
            print(f"   Final Success Rate: {final_stats['success_rate']}%")
        
        print(f"\n🛡️  PoplaShield is now a battle-tested, evolved defense system!")
        print("   The shield has learned to adapt and will be stronger next time.")
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Training interrupted by user")
        if 'trainer' in locals():
            trainer.stop_training()
        print("💾 Saving current progress...")
        if 'shield' in locals():
            shield.defense_engine.save_state()
        print("✅ Progress saved. Training can be resumed later.")
        
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        logging.error(f"Training error: {e}")
        if 'shield' in locals():
            shield.defense_engine.save_state()
        print("💾 Current state saved despite error.")
        sys.exit(1)

if __name__ == "__main__":
    main()
