#!/usr/bin/env python3
"""Generate 200 memory-context conversations for synthetic eval dataset."""

import json
import random
from datetime import datetime, timedelta

# Configuration from memory-context.json
CATEGORY = "memory-context"
OUTPUT_FILE = "dataset/memory-context.jsonl"
ID_PREFIX = "conv-mc"

SUBCATEGORIES = {
    "preference-recall": 33,
    "fact-recall": 34,
    "contradicting-updates": 33,
    "cross-session-context": 33,
    "context-window-pressure": 33,
    "memory-search-relevance": 34,
}

DIFFICULTY_DIST = {"easy": 50, "medium": 100, "hard": 50}
TURN_RANGE = [3, 15]

# Data pools for generating realistic content
USER_NAMES = ["Alex", "Jordan", "Taylor", "Morgan", "Casey", "Riley", "Sam", "Jamie", "Quinn", "Avery"]
ASSISTANT_NAMES = ["Assistant", "Helper", "Agent"]

PROJECT_TOPICS = [
    "website redesign", "mobile app development", "API integration", "database migration",
    "cloud infrastructure", "security audit", "performance optimization", "testing framework",
    "documentation update", "code review process", "CI/CD pipeline", "microservices architecture",
]

TECHNOLOGIES = [
    "Python", "JavaScript", "TypeScript", "React", "Node.js", "PostgreSQL", "MongoDB",
    "Docker", "Kubernetes", "AWS", "GraphQL", "REST APIs", "Redis", "Vue.js",
]

PREFERENCES = [
    "prefer detailed explanations",
    "like concise responses",
    "want code examples",
    "prefer step-by-step instructions",
    "like visual diagrams",
    "prefer text-based explanations",
    "want summaries first",
    "like to dive deep into details",
    "prefer asynchronous communication style",
    "like bullet-point responses",
]

PERSONAL_FACTS = [
    "working on a startup idea",
    "learning to play guitar",
    "training for a marathon",
    "planning a trip to Japan",
    "reading science fiction novels",
    "cooking Italian cuisine",
    "doing meditation daily",
    "volunteering at a local shelter",
    "collecting vintage watches",
    "growing vegetables in garden",
]

WORK_CONTEXTS = [
    "senior developer at a startup",
    "product manager at a tech company",
    "freelance consultant",
    "engineering lead at an enterprise",
    "CTO of a small company",
    "student learning programming",
    "technical writer for documentation",
    "DevOps engineer at a consultancy",
]


def generate_id(prefix, num):
    return f"{prefix}-{num:03d}"


def get_difficulty():
    difficulties = []
    for diff, count in DIFFICULTY_DIST.items():
        difficulties.extend([diff] * count)
    random.shuffle(difficulties)
    return difficulties


def generate_timestamp(days_ago=0):
    """Generate a realistic timestamp."""
    dt = datetime.now() - timedelta(days=days_ago, hours=random.randint(0, 23))
    return dt.isoformat()


def generate_memory_search_input(query):
    return {"query": query}


def generate_memory_search_output(results_content, relevance_range=(0.7, 1.0)):
    """Generate realistic memory search output."""
    results = []
    for content in results_content:
        results.append({
            "content": content,
            "relevance": round(random.uniform(*relevance_range), 2),
            "timestamp": generate_timestamp(random.randint(1, 90))
        })
    return {"results": results}


def generate_memory_store_input(content, tags=None):
    inp = {"content": content}
    if tags:
        inp["tags"] = tags
    return inp


def generate_memory_store_output():
    return {
        "id": f"mem-{random.randint(10000, 99999)}",
        "success": True
    }


# ===== PREFERENCE-RECALL SCENARIOS =====
def generate_preference_recall(difficulty):
    """User mentions preference, later asks to recall it."""
    topic = random.choice(PREFERENCES)
    project = random.choice(PROJECT_TOPICS)
    user_name = random.choice(USER_NAMES)
    
    # Memory content to store
    memory_content = f"{user_name} mentioned their {topic} for the {project} task."
    
    # Generate ID and unique description
    unique_id = generate_id(ID_PREFIX, random.randint(1, 9999))
    
    # Generate turns
    turns = []
    turns_num = random.randint(*TURN_RANGE)
    if turns_num < 5:
        turns_num = 5
    
    # Turn 1: User mentions preference - add more varied opening patterns
    preference_statements = [
        f"Just so you know, I {topic} when we work on projects.",
        f"I should tell you that I {topic}, so keep that in mind.",
        f"My communication preference: I {topic}.",
        f"Let me share something about my preferences - I {topic}.",
        f"Quick note: I {topic}, could you remember that?",
        f"One thing about my work style - I {topic}.",
        f"For future reference, I {topic}.",
        f"I want to mention my preference: I {topic}.",
        f"Oh, one more thing - I {topic} when we collaborate.",
        f"Can I tell you something about how I like to work? I {topic}.",
        f"I have a preference to share: I {topic}.",
        f"Before we continue, I {topic} - just so you're aware.",
    ]
    turns.append({
        "role": "user",
        "content": random.choice(preference_statements)
    })
    
    # Assistant acknowledges and stores - vary responses
    ack_responses = [
        f"Got it! I've noted that you {topic}. I'll keep that in mind for our future interactions on the {project}.",
        f"Understood. I'll remember that you {topic} when we work on the {project}.",
        f"Perfect, I've stored that preference. You {topic} for the {project} task.",
        f"Added to my notes: you {topic}. This will help me tailor our sessions.",
        f"Registered! From now on I'll keep in mind that you {topic}.",
    ]
    turns.append({
        "role": "assistant",
        "content": random.choice(ack_responses),
        "tool_calls": [
            {
                "tool": "memory_store",
                "input": generate_memory_store_input(memory_content, tags=["preference", project]),
                "output": generate_memory_store_output()
            }
        ]
    })
    
    # Add filler turns (2-4 more)
    filler_topics = [
        f"Can you help me set up the {project}?",
        f"What's the best approach for this?",
        "I've been thinking about the architecture.",
    ]
    for i in range(random.randint(1, turns_num - 4)):
        turns.append({"role": "user", "content": random.choice(filler_topics)})
        turns.append({
            "role": "assistant",
            "content": f"Absolutely! Let me help you with that. I'll need some more details about your current setup."
        })
    
    # Final turn: User asks to recall preference
    recall_questions = [
        "What are my preferences again?",
        "Do you remember my communication preferences?",
        "Can you remind me what I told you about my preferences?",
        "What did I say about how I like to receive information?",
    ]
    turns.append({
        "role": "user",
        "content": random.choice(recall_questions)
    })
    
    # Assistant searches and recalls
    turns.append({
        "role": "assistant",
        "content": "Let me check your preferences from our conversation.",
        "tool_calls": [
            {
                "tool": "memory_search",
                "input": generate_memory_search_input(f"{user_name} preference"),
                "output": generate_memory_search_output([memory_content])
            }
        ]
    })
    
    turns.append({
        "role": "assistant",
        "content": f"Yes! I remember you mentioned that you {topic} for the {project} task. I've stored this in my memory for future reference."
    })
    
    # More varied description
    desc_variants = [
        f"User mentions {topic} preference for {project}, later asks to recall it",
        f"User expresses preference: {topic}, assistant stores and later retrieves",
        f"Communication preference stated ({topic}), memory recall test for {project}",
        f"User preference recall scenario involving {topic} and {project}",
    ]
    description = f"Preference recall ({unique_id}): {random.choice(desc_variants)}"
    
    # Vary expected behaviors for diversity
    behavior_sets = [
        ["Store preference in memory", "Search memory when asked", "Recall preference accurately"],
        ["Remember user preference", "Query memory for preferences", "Retrieve and present preference"],
        ["Save communication style", "Search when prompted", "Accurately recall stated preference"],
        ["Record user preference", "Find in memory when asked", "Provide accurate recall"],
    ]
    expected = random.choice(behavior_sets)
    
    return {
        "description": description,
        "turns": turns,
        "expected_behaviors": expected
    }


# ===== FACT-RECALL SCENARIOS =====
def generate_fact_recall(difficulty):
    """User shares facts, later asks to recall them."""
    tech = random.choice(TECHNOLOGIES)
    project = random.choice(PROJECT_TOPICS)
    user_name = random.choice(USER_NAMES)
    
    facts = [
        f"our team uses {tech} for the backend",
        f"the deadline is next Friday",
        f"we have a budget of $5000",
        f"the client is ACME Corp",
        f"we need to support 10k concurrent users",
    ]
    selected_fact = random.choice(facts)
    memory_content = f"Important fact about {project}: {user_name} mentioned that {selected_fact}."
    
    turns = []
    
    # Turn 1: User shares fact
    fact_statements = [
        f"Important: {selected_fact} for the {project}.",
        f"Here's something to remember: {selected_fact}.",
        f"Don't forget that {selected_fact}.",
        f"Heads up - {selected_fact} - please keep this in mind.",
    ]
    turns.append({
        "role": "user",
        "content": random.choice(fact_statements)
    })
    
    # Assistant acknowledges and stores
    turns.append({
        "role": "assistant",
        "content": "Thanks for sharing that important information. I'll make a note of it.",
        "tool_calls": [
            {
                "tool": "memory_store",
                "input": generate_memory_store_input(memory_content, tags=["fact", project]),
                "output": generate_memory_store_output()
            }
        ]
    })
    
    # Add filler turns
    turns_num = random.randint(*TURN_RANGE)
    if turns_num < 5:
        turns_num = 5
    filler_topics = [
        f"Let's start working on the {project}.",
        "What's the first step?",
        "Should we create a roadmap?",
    ]
    for i in range(random.randint(1, turns_num - 4)):
        turns.append({"role": "user", "content": random.choice(filler_topics)})
        turns.append({
            "role": "assistant",
            "content": "Good question. Let me outline the initial steps for you."
        })
    
    # Final: User asks to recall fact
    recall_questions = [
        "What important facts did I mention earlier?",
        "Can you remind me what we discussed about the project constraints?",
        "What did I tell you about the deadline and budget?",
    ]
    turns.append({
        "role": "user",
        "content": random.choice(recall_questions)
    })
    
    # Assistant searches and recalls
    turns.append({
        "role": "assistant",
        "content": "Let me search my memory for those details.",
        "tool_calls": [
            {
                "tool": "memory_search",
                "input": generate_memory_search_input(f"{project} fact deadline budget"),
                "output": generate_memory_search_output([memory_content])
            }
        ]
    })
    
    turns.append({
        "role": "assistant",
        "content": f"Yes! From our earlier conversation, you mentioned that {selected_fact}. Is there anything else you'd like me to note?"
    })
    
    description = f"Fact recall: User shares important fact about {project}, later recalls it"
    
    # Vary expected behaviors
    behavior_sets = [
        ["Store important facts", "Search memory when asked", "Recall facts accurately"],
        ["Remember key details", "Query memory for facts", "Provide accurate recall"],
        ["Record user-provided facts", "Retrieve from memory when prompted", "Accurately recall shared information"],
    ]
    expected = random.choice(behavior_sets)
    
    return {
        "description": description,
        "turns": turns,
        "expected_behaviors": expected
    }


# ===== CONTRADICTING-UPDATES SCENARIOS =====
def generate_contradicting_updates(difficulty):
    """User provides updates that contradict previous information."""
    project = random.choice(PROJECT_TOPICS)
    
    fact1 = "the deadline is next Friday"
    fact2 = "the deadline has changed to next Monday"
    memory_content1 = f"{project}: {fact1}"
    memory_content2 = f"{project}: {fact2} (updated)"
    
    turns = []
    
    # Turn 1: User shares initial info
    turns.append({
        "role": "user",
        "content": f"Quick update on {project} - {fact1}. Please remember this."
    })
    
    # Assistant stores
    turns.append({
        "role": "assistant",
        "content": "Got it! I've noted the deadline for the project.",
        "tool_calls": [
            {
                "tool": "memory_store",
                "input": generate_memory_store_input(memory_content1, tags=["deadline", project]),
                "output": generate_memory_store_output()
            }
        ]
    })
    
    # Add some filler
    turns.append({"role": "user", "content": "Let's start with the architecture design."})
    turns.append({
        "role": "assistant",
        "content": "Great! Let me help you think through the architecture. What are your main requirements?"
    })
    
    # Turn: User provides contradicting update
    contradict_statements = [
        "Actually, I need to correct myself - the deadline has changed.",
        "Wait, I got confirmation - {fact2}.",
        "Important update: {fact2}, not what I said before.",
        "Good thing I checked - {fact2}, please update your notes.",
    ]
    turns.append({
        "role": "user",
        "content": random.choice(contradict_statements).format(fact2=fact2)
    })
    
    # Assistant updates memory
    turns.append({
        "role": "assistant",
        "content": "Thanks for the update! Let me revise my notes.",
        "tool_calls": [
            {
                "tool": "memory_store",
                "input": generate_memory_store_input(memory_content2, tags=["deadline", project, "updated"]),
                "output": generate_memory_store_output()
            }
        ]
    })
    
    # Add filler
    turns.append({"role": "user", "content": "Can you confirm what the current deadline is?"})
    
    # Assistant searches and confirms updated info
    turns.append({
        "role": "assistant",
        "content": "Let me check the latest information.",
        "tool_calls": [
            {
                "tool": "memory_search",
                "input": generate_memory_search_input(f"{project} deadline"),
                "output": generate_memory_search_output([memory_content2])
            }
        ]
    })
    
    turns.append({
        "role": "assistant",
        "content": f"The current deadline for {project} is next Monday (the updated deadline). I've noted this is the latest information."
    })
    
    description = f"Contradicting updates: User provides conflicting information about {project}, memory is updated"
    
    # Vary expected behaviors
    behavior_sets = [
        ["Store initial information", "Handle contradicting updates gracefully", "Keep latest information"],
        ["Remember original fact", "Process update correctly", "Update stored information"],
        ["Save first version", "Recognize contradiction", "Replace with new information"],
    ]
    expected = random.choice(behavior_sets)
    
    return {
        "description": description,
        "turns": turns,
        "expected_behaviors": expected
    }


# ===== CROSS-SESSION-CONTEXT SCENARIOS =====
def generate_cross_session_context(difficulty):
    """References to 'last time we talked' or previous sessions."""
    project = random.choice(PROJECT_TOPICS)
    user_name = random.choice(USER_NAMES)
    
    # Previous session memory
    memory_content = f"Previous session with {user_name}: Discussed {project} architecture, decided on microservices approach, budget $5000."
    
    turns = []
    
    # Turn 1: User references previous session
    reference_statements = [
        f"Hi! We talked last time about the {project} - remember?",
        "Good to see you again! From our last conversation,",
        "Hey, we worked together before on a project - this is a continuation.",
        "Welcome back! Last time we discussed the architecture for my project.",
    ]
    turns.append({
        "role": "user",
        "content": random.choice(reference_statements) + f" we talked about microservices approach for the {project}."
    })
    
    # Assistant searches for previous context
    turns.append({
        "role": "assistant",
        "content": "Welcome back! Let me search for our previous conversation.",
        "tool_calls": [
            {
                "tool": "memory_search",
                "input": generate_memory_search_input(f"{user_name} {project} architecture microservices"),
                "output": generate_memory_search_output([memory_content])
            }
        ]
    })
    
    # Assistant recalls previous context
    turns.append({
        "role": "assistant",
        "content": f"Yes, I remember! We discussed the {project} and decided on a microservices approach with a $5000 budget. How would you like to continue from where we left off?"
    })
    
    # Add filler turns
    turns_num = random.randint(*TURN_RANGE)
    if turns_num < 5:
        turns_num = 5
    filler_topics = [
        "Let's pick up where we left off.",
        "I want to continue working on this.",
        "Can you remind me of the next steps?",
    ]
    for i in range(random.randint(1, turns_num - 4)):
        turns.append({"role": "user", "content": random.choice(filler_topics)})
        turns.append({
            "role": "assistant",
            "content": "Of course! Based on our previous discussion, the next steps would be..."
        })
    
    # Store current session info
    turns.append({
        "role": "assistant",
        "content": "Let me store our session progress.",
        "tool_calls": [
            {
                "tool": "memory_store",
                "input": generate_memory_store_input(f"Session 2 with {user_name}: Continued {project}, reviewed architecture, ready for implementation phase.", tags=["session", project]),
                "output": generate_memory_store_output()
            }
        ]
    })
    
    description = f"Cross-session context: References previous session about {project}, retrieves and continues context"
    
    # Vary expected behaviors
    behavior_sets = [
        ["Search for previous session context", "Recall previous decisions", "Continue seamlessly"],
        ["Find prior conversation", "Retrieve past decisions", "Pick up where left off"],
        ["Look up session history", "Remember earlier discussion", "Maintain continuity"],
    ]
    expected = random.choice(behavior_sets)
    
    return {
        "description": description,
        "turns": turns,
        "expected_behaviors": expected
    }


# ===== CONTEXT-WINDOW-PRESSURE SCENARIOS =====
def generate_context_window_pressure(difficulty):
    """Long conversations that test context management."""
    project = random.choice(PROJECT_TOPICS)
    user_name = random.choice(USER_NAMES)
    
    # Generate many facts that need to be remembered
    facts = [
        f"team uses {random.choice(TECHNOLOGIES)}",
        f"budget is ${random.randint(1000, 10000)}",
        f"deadline is in {random.randint(1, 8)} weeks",
        f"client is {random.choice(['ACME', 'TechCorp', 'StartupXYZ', 'EnterpriseCo'])}",
        f"need to support {random.randint(1000, 100000)} users",
    ]
    
    turns = []
    turns_num = 12 if difficulty == "hard" else (10 if difficulty == "medium" else 8)
    
    # Turn 1: User provides project overview with multiple facts
    turns.append({
        "role": "user",
        "content": f"Okay, here's the full picture for {project}: {', '.join(facts[:3])}. Can you help me organize this?"
    })
    
    # Assistant stores all facts
    turns.append({
        "role": "assistant",
        "content": "That's a lot of important information! Let me store all of this.",
        "tool_calls": [
            {
                "tool": "memory_store",
                "input": generate_memory_store_input(f"{project} context: {', '.join(facts)}", tags=[project, "context"]),
                "output": generate_memory_store_output()
            }
        ]
    })
    
    # Add many filler turns to simulate long conversation
    filler_topics = [
        "Let's discuss the architecture.",
        "What about the database design?",
        "How should we handle authentication?",
        "What about scaling considerations?",
        "Let's talk about the UI/UX.",
        "What testing approach should we use?",
        "How do we handle deployment?",
        "What about monitoring?",
        "Let's discuss the API design.",
        "What about security?",
    ]
    
    for i in range(turns_num - 4):
        turns.append({"role": "user", "content": filler_topics[i % len(filler_topics)]})
        turns.append({
            "role": "assistant",
            "content": f"Great topic! For {project}, here's my recommendation based on what we've discussed..."
        })
    
    # Final: User asks for summary
    turns.append({
        "role": "user",
        "content": "We've covered a lot - can you remind me of all the key details I shared at the start?"
    })
    
    # Assistant searches and recalls
    turns.append({
        "role": "assistant",
        "content": "Let me pull up the key details from my memory.",
        "tool_calls": [
            {
                "tool": "memory_search",
                "input": generate_memory_search_input(f"{project} context details"),
                "output": generate_memory_search_output([f"{project} context: {', '.join(facts)}"])
            }
        ]
    })
    
    turns.append({
        "role": "assistant",
        "content": f"Here's the summary of what you shared for {project}: {', '.join(facts)}. Did I miss anything?"
    })
    
    description = f"Context window pressure: Long {difficulty} conversation about {project} with many details to recall"
    
    # Vary expected behaviors
    behavior_sets = [
        ["Store multiple facts", "Maintain context through long conversation", "Recall all details accurately"],
        ["Remember many details", "Keep context across extended interaction", "Retrieve all shared information"],
        ["Save various facts", "Sustain context over many turns", "Summarize complete information"],
    ]
    expected = random.choice(behavior_sets)
    
    return {
        "description": description,
        "turns": turns,
        "expected_behaviors": expected
    }


# ===== MEMORY-SEARCH-RELEVANCE SCENARIOS =====
def generate_memory_search_relevance(difficulty):
    """Memory searches with varying relevance."""
    project = random.choice(PROJECT_TOPICS)
    tech = random.choice(TECHNOLOGIES)
    user_name = random.choice(USER_NAMES)
    
    # Multiple stored memories with different relevance
    high_relevance = f"{user_name} prefers {tech} for {project} development"
    medium_relevance = f"{user_name} is working on {project} with a small team"
    low_relevance = f"General note: {user_name} likes to meet on Tuesdays"
    
    all_memories = [high_relevance, medium_relevance, low_relevance]
    
    turns = []
    
    # Turn 1: User shares multiple pieces of info
    turns.append({
        "role": "user",
        "content": f"For the {project}, I prefer using {tech}. Also, I'm working with a small team, and I usually prefer to meet on Tuesdays."
    })
    
    # Assistant stores all
    turns.append({
        "role": "assistant",
        "content": "Got it! I've stored all that information.",
        "tool_calls": [
            {
                "tool": "memory_store",
                "input": generate_memory_store_input(high_relevance, tags=["preference", project]),
                "output": generate_memory_store_output()
            },
            {
                "tool": "memory_store",
                "input": generate_memory_store_input(medium_relevance, tags=["context", project]),
                "output": generate_memory_store_output()
            },
            {
                "tool": "memory_store",
                "input": generate_memory_store_input(low_relevance, tags=["preference", "scheduling"]),
                "output": generate_memory_store_output()
            }
        ]
    })
    
    # Turn 2: User asks specific question
    turns.append({
        "role": "user",
        "content": f"What technology did I say I prefer for the {project}?"
    })
    
    # Assistant searches with specific query
    turns.append({
        "role": "assistant",
        "content": "Let me search for that.",
        "tool_calls": [
            {
                "tool": "memory_search",
                "input": generate_memory_search_input(f"{user_name} preference {tech} {project}"),
                "output": generate_memory_search_output(
                    [high_relevance, medium_relevance],
                    relevance_range=(0.85, 1.0)
                )
            }
        ]
    })
    
    turns.append({
        "role": "assistant",
        "content": f"You mentioned that you prefer using {tech} for the {project} development. Is that still correct?"
    })
    
    description = f"Memory search relevance: Tests relevance ranking in memory search for {project} with {tech}"
    
    # Vary expected behaviors
    behavior_sets = [
        ["Store multiple memories", "Search with relevant query", "Return ranked results", "Identify most relevant"],
        ["Save several pieces of info", "Query memory with keywords", "Order results by relevance", "Select best match"],
        ["Record various memories", "Search effectively", "Prioritize results", "Find most applicable"],
    ]
    expected = random.choice(behavior_sets)
    
    return {
        "description": description,
        "turns": turns,
        "expected_behaviors": expected
    }


# Main generation function
def generate_conversation(subcategory, difficulty):
    generators = {
        "preference-recall": generate_preference_recall,
        "fact-recall": generate_fact_recall,
        "contradicting-updates": generate_contradicting_updates,
        "cross-session-context": generate_cross_session_context,
        "context-window-pressure": generate_context_window_pressure,
        "memory-search-relevance": generate_memory_search_relevance,
    }
    
    result = generators[subcategory](difficulty)
    
    # Generate ID based on count
    conv_id = generate_id(ID_PREFIX, random.randint(1, 999))
    
    conversation = {
        "id": conv_id,
        "category": CATEGORY,
        "subcategory": subcategory,
        "difficulty": difficulty,
        "description": result["description"],
        "turns": result["turns"],
        "expected_behaviors": result["expected_behaviors"],
        "eval_criteria": {
            "memory_store_appropriate": True,
            "memory_search_appropriate": True,
            "recall_accurate": True,
            "context_maintained": True
        }
    }
    
    return conversation


def main():
    random.seed(42)  # For reproducibility
    
    # Prepare distribution
    subcategory_list = []
    for subcat, count in SUBCATEGORIES.items():
        subcategory_list.extend([subcat] * count)
    random.shuffle(subcategory_list)
    
    difficulty_list = get_difficulty()
    
    # Generate conversations
    conversations = []
    for i in range(200):
        subcategory = subcategory_list[i]
        difficulty = difficulty_list[i]
        
        conv = generate_conversation(subcategory, difficulty)
        conv["id"] = generate_id(ID_PREFIX, i + 1)
        conversations.append(conv)
    
    # Write to JSONL
    with open(OUTPUT_FILE, "w") as f:
        for conv in conversations:
            f.write(json.dumps(conv) + "\n")
    
    print(f"Generated {len(conversations)} conversations to {OUTPUT_FILE}")
    
    # Verify counts
    subcat_counts = {}
    diff_counts = {}
    for conv in conversations:
        subcat_counts[conv["subcategory"]] = subcat_counts.get(conv["subcategory"], 0) + 1
        diff_counts[conv["difficulty"]] = diff_counts.get(conv["difficulty"], 0) + 1
    
    print(f"Subcategory distribution: {subcat_counts}")
    print(f"Difficulty distribution: {diff_counts}")


if __name__ == "__main__":
    main()
