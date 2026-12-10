#!/usr/bin/env python3
"""
Simple test script - creates one video without FFmpeg
Tests: Topic -> Script -> Placeholder images/audio
"""
import sys
from pathlib import Path

# Add current dir to path
sys.path.insert(0, str(Path(__file__).parent))

from core import Database, StateMachine, BudgetGuard, TelegramNotifier, setup_logging
from agents import TopicAgent, ScriptAgent, CharacterAgent
import yaml
from dotenv import load_dotenv

def main():
    load_dotenv()
    logger = setup_logging()
    
    print("\n" + "="*50)
    print("🧪 SIMPLE TEST - Topic + Script + Placeholders")
    print("="*50 + "\n")
    
    # Load config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    import os
    config['gemini_api_key'] = os.getenv('GEMINI_API_KEY')
    
    # Initialize
    db = Database()
    state_machine = StateMachine(db)
    budget_guard = BudgetGuard(db, config)
    notifier = TelegramNotifier(db)
    
    print("✅ Core initialized\n")
    
    # Create new video
    video_id = db.create_video('short')
    print(f"📹 Created video #{video_id}\n")
    
    # 1. Topic Selection
    print("1️⃣ Selecting topic...")
    topic_agent = TopicAgent(db, config, budget_guard)
    topic_data = topic_agent.select_topic('short')
    
    db.update_video(
        video_id,
        topic=topic_data['topic'],
        theme=topic_data['theme']
    )
    state_machine.transition(video_id, 'TOPIC_OK')
    
    print(f"   ✅ Topic: {topic_data['theme']}")
    print(f"   📝 {topic_data['topic']}\n")
    
    # 2. Script Generation
    print("2️⃣ Generating script...")
    script_agent = ScriptAgent(db, config, budget_guard)
    script = script_agent.generate_script(topic_data, 'short')
    
    db.update_video(
        video_id,
        title=script['title'],
        description=script['description'],
        tags=','.join(script['tags']),
        script_json=yaml.dump(script)
    )
    state_machine.transition(video_id, 'SCRIPT_OK')
    
    print(f"   ✅ Title: {script['title']}")
    print(f"   🎬 Scenes: {len(script['scenes'])}\n")
    
    # 3. Create placeholder images
    print("3️⃣ Creating placeholder images...")
    character_agent = CharacterAgent(db, config, budget_guard)
    
    for idx, scene in enumerate(script['scenes']):
        image_path = character_agent.generate_scene_image(
            video_id,
            idx,
            scene['image_prompt']
        )
        
        # Save scene to database
        conn = db.connect()
        conn.execute('''
            INSERT INTO scenes (video_id, idx, narration, image_prompt, image_path, status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (video_id, idx, scene['narration'], scene['image_prompt'], image_path, 'DONE'))
        conn.commit()
        
        print(f"   ✅ Scene {idx+1}: {image_path}")
    
    state_machine.transition(video_id, 'IMAGES_OK')
    print()
    
    # 4. Summary
    print("="*50)
    print("✅ TEST TUGADI!")
    print("="*50)
    print(f"\n📊 Natija:")
    print(f"   Video ID: {video_id}")
    print(f"   Status: IMAGES_OK")
    print(f"   Theme: {topic_data['theme']}")
    print(f"   Title: {script['title']}")
    print(f"   Scenes: {len(script['scenes'])}")
    print(f"\n📂 Rasmlar: media/images/")
    print(f"🗄️  Database: db/agent.db")
    
    # Send notification
    notifier.success(f"Test muvaffaqiyatli!\n\nVideo #{video_id}\n{script['title']}")
    
    print("\n✅ Telegram xabar yuborildi!\n")
    
    # Show budget
    budget_status = budget_guard.get_budget_status()
    print(f"💰 Xarajat: ${budget_status['daily']['used']:.4f}")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
