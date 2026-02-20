import csv
import random

diet_intents = {
    "high_protein": {
        "queries": [
            "What should I eat?", "Give me a high protein food", "What are good protein sources?",
            "protein important why", "Need protein recommendations", "What meats can I eat?",
            "Can I eat paneer?", "Is chicken good?", "Best foods for muscle repair",
            "I need to heal my tissues, what to eat?", "Recommend protein diet", "What is a good diet?"
        ],
        "response": "For optimal tissue healing and muscle repair, focus on high-protein foods like chicken, beans, lentils, tofu, and paneer. These give your body the necessary building blocks for recovery."
    },
    "anti_inflammatory": {
        "queries": [
            "swelling foods reduce", "How to reduce swelling?", "Foods for inflammation",
            "My knee is swollen what to eat", "Anti-inflammatory diet", "Is turmeric good?",
            "Ginger for swelling?", "What helps with joint inflammation", "Are berries good for me?",
            "How can diet help my swelling"
        ],
        "response": "To help reduce swelling and inflammation naturally, try incorporating foods like turmeric, ginger, blueberries, fatty fish, and leafy greens into your meals."
    },
    "hydration": {
        "queries": [
            "water drink hydrated", "How much water should I drink?", "Am I drinking enough water?",
            "thirsty all the time", "Hydration after surgery", "Should I drink water?",
            "fluid intake advice", "How many glasses of water", "Can I drink juice instead of water?"
        ],
        "response": "Hydration is crucial. Aim for 8-10 glasses (about 2-2.5 liters) of water daily to keep your body hydrated, aid digestion, and flush out toxins effectively."
    },
    "spicy_food": {
        "queries": [
            "spicy food stomach", "Can I eat spicy food?", "Is it okay to eat chili?",
            "My stomach hurts after spicy food", "Diet to avoid stomach upset", "Can I have hot sauce?",
            "craving spicy food", "Will spicy food hurt my stomach?"
        ],
        "response": "It's best to avoid overly spicy or highly processed foods right after surgery. They can cause stomach upset or acid reflux, especially if you are taking certain pain medications."
    },
    "appetite_loss": {
        "queries": [
            "no appetite eat nothing", "I don't feel like eating", "Loss of appetite",
            "Can't eat", "Food makes me nauseous", "Not hungry at all",
            "What to do if I have no appetite?", "Is it normal to not want to eat?"
        ],
        "response": "Loss of appetite is very common after surgery and anesthesia. Don't force large meals. Instead, try eating small, frequent, and easily digestible meals like khichdi, plain rice, or light soups."
    },
    "dairy_calcium": {
        "queries": [
            "dairy milk curd yogurt", "Is milk good for bones?", "How to get calcium?",
            "Can I eat yogurt?", "Curd after surgery", "Need calcium for bone healing",
            "What dairy can I have?", "Is cheese okay?"
        ],
        "response": "Light dairy options like curd, yogurt, and milk are excellent for gut health and provide essential calcium and vitamin D, which are vital for bone recovery and strength."
    },
    "greeting": {
        "queries": [
            "hello", "hi", "hey", "good morning", "good evening", "howdy", "what's up", "hey there"
        ],
        "response": "Hello! I am your Nutrition AI. How can I help you with your post-surgery diet today? You can ask me about protein, swelling, hydration, or appetite."
    }
}

therapy_intents = {
    "anxiety": {
        "queries": [
            "feel anxious scared panic", "I am having a panic attack", "Why am I so anxious?",
            "Recovery gives me anxiety", "Heart is racing scared", "I feel overwhelmed",
            "How to deal with anxiety", "Nervous about my progress", "Too much stress",
            "I can't breathe I'm panicking", "Stress is killing me", "Mind is racing",
            "I feel so unsettled and nervous", "Worrying about everything", "Constant worrying",
            "I am hyperventilating", "Nervous breakdown", "I can't calm down"
        ],
        "response": "It is completely normal to feel highly anxious or overwhelmed right now. Your body and mind have been through a lot. Try this: sit comfortably, inhale slowly through your nose for 4 seconds, and exhale heavily out your mouth for 6 seconds. Repeat this 5 times."
    },
    "patience_progress": {
        "queries": [
            "get better ever heal", "Will I ever recover?", "Taking too long to heal",
            "No progress being made", "I feel stuck", "When will I be normal?",
            "Healing is so slow", "I am losing hope", "Frustrated with recovery",
            "Why is this taking forever", "I'm not getting better", "Stuck in a rut",
            "I want to speed up my healing", "Zero progress today", "I feel like I'm moving backwards",
            "Setbacks are frustrating", "Will I walk the same again"
        ],
        "response": "Healing is not a straight line. There will be days where you feel stuck or like you're moving backwards. This is normal. Try comparing how you feel right now to the day after your surgery, rather than comparing yesterday to today."
    },
    "pain_depression": {
        "queries": [
            "pain depressed sad hurt", "I am crying because of pain", "The pain is making me depressed",
            "I feel sad all the time", "Hurts so much", "Can't handle the pain",
            "Pain is ruining my mood", "Why does it hurt so bad", "Constant pain depression",
            "Unbearable agony", "Pain is making me cry", "I just want the pain to stop",
            "Hurting mentally and physically", "The pain is too intense", "Feeling completely hopeless"
        ],
        "response": "Chronic, intense physical pain directly impacts the brain's emotional centers, making depression a common side effect of physical recovery. Please do not suffer in silence. Ensure you are taking prescribed pain relievers, and communicate this distress to your doctor."
    },
    "insomnia": {
        "queries": [
            "cant sleep insomnia wake tired", "I can't fall asleep", "Waking up at night",
            "Pain keeps me awake", "How to sleep better", "Insomnia after surgery",
            "So tired but can't sleep", "Help me sleep", "My sleep cycle is broken",
            "Haven't slept in days", "Nightmares about the hospital", "Waking up in cold sweats",
            "Tossing and turning", "Restless legs at night", "Medication keeps me awake"
        ],
        "response": "Disruptions to the sleep cycle are extremely common due to medication, discomfort, and lack of daytime physical activity. Create a dark, cool environment. Avoid staring closely at screens, and consider a warm cup of herbal tea or asking your doctor about sleep aids."
    },
    "burden_useless": {
        "queries": [
            "feel useless burden", "I hate relying on others", "I am a burden to my family",
            "Can't do anything myself", "I feel so helpless", "I want to be independent",
            "Hate asking for help", "I am ruining everyone's life", "Family has to do everything",
            "I feel guilty for needing help", "Guilt over surgery", "I'm just a problem for others"
        ],
        "response": "Guilt over needing help is a very common emotional hurdle. But you are NOT useless! Your primary 'job' right now is healing. People help you because they love you, and you would do the exact same thing if the roles were reversed. Let them care for you."
    },
    "fear": {
        "queries": [
            "scared afraid fear", "I am scared of moving", "Afraid I will break something",
            "What if it doesn't heal right", "Terrified of the pain", "Fear of re-injury",
            "I don't trust my body anymore", "Afraid of falling", "Terrified of the surgical site",
            "Scared I ruined the surgery", "What if I pop a stitch", "I'm terrified to walk"
        ],
        "response": "Fear of moving or re-injury (kinesiophobia) is a major psychological barrier post-surgery. Your body is much stronger than you think. Focus strictly on taking tiny, controlled movements guided by your physical therapist."
    },
    "normalcy": {
        "queries": [
            "normal when time", "Is this normal?", "When will this end",
            "I just want my life back", "How long until I am healed", "What is the timeline",
            "Missing my old life", "Will things ever be normal again", "I hate this new normal",
            "Can I go back to sports", "When can I drive", "Tired of being a patient"
        ],
        "response": "It's hard mourning your 'normal' life, but the goal is to build a new capacity for strength. Trust the timeline given by your doctor, and find joy in small, low-effort hobbies right now like reading, podcasts, or calling friends."
    },
    "anger_frustration": {
         "queries": [
              "angry mad furious", "I hate this", "Why did this happen to me",
              "I am so frustrated", "Losing my temper", "Irritable and angry",
              "Snapping at my family", "I'm just mad at the world", "So unfair"
         ],
         "response": "Anger is often a secondary emotion masking pain, fear, or a sense of lost control. It's wildly frustrating to lose your independence. It's okay to feel angry. Try venting this frustration into a journal, or squeezing a stress ball."
    },
    "loneliness": {
         "queries": [
              "alone lonely isolated", "Nobody understands", "Feeling completely alone",
              "I am isolated from the world", "My friends forgot about me", "Stuck in this room",
              "I miss people", "Cabin fever", "Being stuck at home is lonely"
         ],
         "response": "Recovery can feel incredibly isolating when the rest of the world keeps spinning. Even if people aren't visiting, reach out. Make a simple phone call or send a text to a friend. You don't have to go through this entirely quietly."
    },
    "greeting": {
        "queries": [
             "hello", "hi", "hey", "good morning", "good evening", "howdy", "what's up", "hey there",
             "Start conversation", "Wake up AI", "I need someone to talk to", "Are you there"
        ],
        "response": "Hello. I am here for you as your Therapy AI. Healing is more than just physical—it's an emotional battle too. What is weighing heavily on your mind today?"
    }
}

# Add synthetic variations (simple repetition with noise to build a larger TF-IDF dictionary)
def generate_dataset(intents_dict, filename):
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['query', 'response'])
        for intent, data in intents_dict.items():
            base_queries = data['queries']
            response = data['response']
            
            # Write base queries
            for q in base_queries:
                writer.writerow([q, response])
                
            # Generate 200 synthetic permutations/variations per intent for deeper robust TF-IDF training
            for _ in range(200):
                # Pick 1 to 4 random base queries and mix words
                sample_qs = random.sample(base_queries, min(4, len(base_queries)))
                words = " ".join(sample_qs).split()
                # Create a jumbled sentence or subset
                if len(words) > 3:
                    subset = random.sample(words, random.randint(3, len(words)))
                    synthetic_query = " ".join(subset).lower()
                    writer.writerow([synthetic_query, response])

generate_dataset(diet_intents, 'diet_dataset.csv')
generate_dataset(therapy_intents, 'therapy_dataset.csv')
print("Synthetic datasets generated!")
