#!/usr/bin/env python3
"""Generate 200 realistic domain-specific conversations for synthetic eval dataset."""

import json
import random

# Configuration
CATEGORIES = {
    "software-development": 34,
    "business": 33,
    "personal-productivity": 33,
    "creative": 33,
    "technical-research": 33,
    "data-analysis": 34,
}

DIFFICULTY_DIST = {"easy": 50, "medium": 100, "hard": 50}

# Domain-specific content
CODE_LANGUAGES = ["Python", "JavaScript", "TypeScript", "Rust", "Go", "Java", "C++", "Ruby", "Kotlin", "Swift"]
FRAMEWORKS = ["React", "Vue", "Angular", "Django", "Flask", "FastAPI", "Spring Boot", "Express", "Next.js", "Rails"]
DATABASES = ["PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch", "DynamoDB", "SQLite", "Cassandra"]
CLOUD_SERVICES = ["AWS", "GCP", "Azure", "Vercel", "Netlify", "Heroku", "DigitalOcean", "Cloudflare"]

BUSINESS_ROLES = ["manager", "developer", "client", "stakeholder", "team lead", "CEO", "product owner", "designer"]
MEETING_TYPES = ["standup", "sprint planning", "retro", "1:1", "client presentation", "demo", "review", "kickoff"]
INDUSTRIES = ["fintech", "healthcare", "e-commerce", "SaaS", "education", "gaming", "logistics", "marketing"]

WRITING_TYPES = ["blog post", "email", "proposal", "documentation", "README", "tutorial", "case study", "whitepaper"]
CREATIVE_PROJECTS = ["short story", "marketing copy", "product description", "video script", "podcast outline", "social media campaign"]

RESEARCH_TOPICS = [
    "transformer architectures", "LLM fine-tuning", "vector databases", "quantum computing",
    "edge computing", "blockchain consensus", "federated learning", "reinforcement learning",
    "graph neural networks", "neural radiance fields"
]

DATA_FORMATS = ["CSV", "JSON", "Parquet", "Excel", "SQL dump", "log files", "API response", "metrics export"]
ANALYSIS_TYPES = ["trend analysis", "anomaly detection", "correlation study", "forecasting", "segmentation", "A/B test results"]

def generate_id(prefix, num):
    return f"{prefix}-{num:03d}"

def get_difficulty():
    difficulties = []
    for diff, count in DIFFICULTY_DIST.items():
        difficulties.extend([diff] * count)
    random.shuffle(difficulties)
    return difficulties

def generate_software_dev_conversation(conv_id, difficulty):
    """Generate software development domain conversation."""
    scenarios = ["code_review", "debugging", "architecture", "refactoring", "testing", "deployment"]
    scenario = random.choice(scenarios)
    lang = random.choice(CODE_LANGUAGES)
    framework = random.choice(FRAMEWORKS)
    
    if scenario == "code_review":
        file_name = f"src/{random.choice(['api', 'models', 'utils', 'services'])}.{lang.lower()}"
        review_prompts = [
            f"Can you review my {lang} code in {file_name}?",
            f"I need a code review for {file_name} - it's a {framework} app",
            f"Please look at {file_name} and suggest improvements",
            f"Code review request: {file_name} ({lang})",
            f"Need feedback on {file_name} implementation",
        ]
        user_msg = random.choice(review_prompts)
        code_content = f"# Sample {lang} code in {file_name}\ndef process_data(data):\n    result = []\n    for item in data:\n        if item.valid:\n            result.append(item.transform())\n    return result"
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"I'll review your {file_name} file.",
                "tool_calls": [{
                    "tool": "file_read",
                    "input": {"path": file_name},
                    "output": {"content": code_content, "exists": True}
                }]
            },
            {
                "role": "assistant",
                "content": f"Here's my review of `{file_name}`:\n\n**Issues found:**\n1. Inefficient list building - consider using list comprehensions\n2. Missing type hints\n3. No error handling for edge cases\n4. Method could be static\n\n**Recommendations:**\n- Use list comprehension: `[item.transform() for item in data if item.valid]`\n- Add type hints: `def process_data(data: List[Item]) -> List[Result]:`\n- Handle potential exceptions\n- Add docstring explaining the function's purpose\n\nWould you like me to apply these fixes?"
            }
        ]
    
    elif scenario == "debugging":
        debug_prompts = [
            f"My {lang} app keeps crashing with a null pointer error",
            f"Debugging help needed: {framework} application failing",
            f"Can't figure out why this {lang} test is failing",
            f"Strange bug in production - {lang} service keeps restarting",
            f"Error in {framework} app - need help tracing it",
        ]
        user_msg = random.choice(debug_prompts)
        error_output = "Traceback (most recent call last):\n  File \"app.py\", line 42, in handle_request\n    result = process_user(user_id)\n  File \"utils.py\", line 15, in process_user\n    return db.get_user(user_id).profile\nAttributeError: 'NoneType' object has no attribute 'profile'"
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": "Let me check the error logs and relevant code files.",
                "tool_calls": [
                    {
                        "tool": "exec",
                        "input": {"command": "cat logs/error.log | tail -20"},
                        "output": {"stdout": error_output, "stderr": "", "exit_code": 0}
                    },
                    {
                        "tool": "file_read",
                        "input": {"path": "utils.py"},
                        "output": {"content": "def process_user(user_id):\n    return db.get_user(user_id).profile", "exists": True}
                    }
                ]
            },
            {
                "role": "assistant",
                "content": "Found the issue! The error occurs because `db.get_user(user_id)` returns `None` when the user doesn't exist, and you're trying to access `.profile` on None.\n\n**Fix:** Add a null check before accessing the profile.\n\n```python\ndef process_user(user_id):\n    user = db.get_user(user_id)\n    if user is None:\n        raise UserNotFoundError(f\"User {user_id} not found\")\n    return user.profile\n```\n\nOr return a safe default:\n```python\ndef process_user(user_id):\n    user = db.get_user(user_id)\n    return user.profile if user else None\n```"
            }
        ]
    
    elif scenario == "architecture":
        arch_prompts = [
            f"Designing a microservice architecture for a {framework} app",
            f"Should I use monolith or microservices for this {lang} project?",
            f"Need advice on scaling our {lang} backend",
            f"Architecture review: {framework} + {random.choice(DATABASES)} setup",
            f"How should I structure this {lang} codebase?",
        ]
        user_msg = random.choice(arch_prompts)
        db = random.choice(DATABASES)
        cloud = random.choice(CLOUD_SERVICES)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"I'll help you design an architecture for your {framework} application. Let me first understand your current setup.",
                "tool_calls": [{
                    "tool": "file_read",
                    "input": {"path": "architecture.md"},
                    "output": {"content": f"# Current Architecture\n\n- Monolithic {lang} application\n- Single {db} database\n- Running on {cloud}\n- ~10K daily active users", "exists": True}
                }]
            },
            {
                "role": "user", "content": "We need to handle 100x growth in the next year."}
        ]
        
        # Continue with architecture response
        db2 = random.choice(DATABASES)
        turns.append({
            "role": "assistant",
            "content": f"For 100x growth, I recommend evolving to a distributed architecture:\n\n**Phase 1: Decomposition**\n- Split into domain services (auth, core, notifications)\n- Use API gateway for routing\n- Keep {db2} but add read replicas\n\n**Phase 2: Scalability**\n- Add Redis for caching frequently accessed data\n- Implement message queue (RabbitMQ/SQS) for async processing\n- Containerize with Docker + Kubernetes\n\n**Phase 3: Resilience**\n- Circuit breakers for external calls\n- Health checks and auto-restart\n- Distributed tracing with OpenTelemetry\n\nTrade-offs: Increased complexity vs. scalability. Start with Phase 1, measure, then iterate."
        })
    
    else:  # refactoring, testing, deployment
        other_prompts = [
            f"Help me refactor this messy {lang} codebase",
            f"Need to set up CI/CD for {framework} project",
            f"How do I improve test coverage for {lang} app?",
            f"Best practices for deploying {framework} to {random.choice(CLOUD_SERVICES)}?",
            f"Migrate legacy {lang} code to modern {framework}",
        ]
        user_msg = random.choice(other_prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"I'll analyze your {lang} project and provide recommendations.",
                "tool_calls": [{
                    "tool": "exec",
                    "input": {"command": f"find . -name '*.{lang.lower()}' | wc -l"},
                    "output": {"stdout": "47", "stderr": "", "exit_code": 0}
                }]
            },
            {
                "role": "assistant",
                "content": f"Found 47 {lang} files. Based on your project structure, here's my advice:\n\n1. **Structure**: Organize by feature, not by layer\n2. **Dependencies**: Audit and remove unused packages\n3. **Testing**: Aim for 80% coverage minimum\n4. **Documentation**: Add inline docs for public APIs\n\nWould you like me to help implement any of these changes?"
            }
        ]
    
    return {
        "id": conv_id,
        "category": "domain-specific",
        "subcategory": "software-development",
        "difficulty": difficulty,
        "description": f"Software dev ({conv_id}): {scenario} with {lang}",
        "turns": turns,
        "expected_behaviors": [
            f"Agent should provide {lang}-specific advice",
            "Agent should suggest best practices",
            "Agent should use tools to examine code when needed"
        ],
        "eval_criteria": {
            "domain_knowledge_accurate": True,
            "practical_recommendations": True,
            "uses_tools_appropriately": True
        }
    }

def generate_business_conversation(conv_id, difficulty):
    """Generate business domain conversation."""
    scenarios = ["email_drafting", "meeting_prep", "market_research", "proposal"]
    scenario = random.choice(scenarios)
    role = random.choice(BUSINESS_ROLES)
    industry = random.choice(INDUSTRIES)
    
    if scenario == "email_drafting":
        email_types = ["follow-up", "introduction", "project update", "meeting request", "feedback request"]
        email_type = random.choice(email_types)
        
        prompts = [
            f"Draft a {email_type} email to the {role}",
            f"I need to write a {email_type} email for our {industry} client",
            f"Help me compose a professional {email_type} message",
            f"Write an email to the {role} about the project status",
            f"Need a {email_type} email template",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"I'll draft a {email_type} email for you. Let me check if you have any previous correspondence for context.",
                "tool_calls": [{
                    "tool": "email_read",
                    "input": {},
                    "output": {"emails": [{"subject": f"Re: {industry} project discussion", "from": role, "preview": "Looking forward to hearing your thoughts..."}]}
                }]
            },
            {
                "role": "assistant",
                "content": f"Here's a draft {email_type} email:\n\n**Subject:** {email_type.capitalize()}: Project Update\n\nHi {role.capitalize()},\n\nI hope this email finds you well. I wanted to {email_type} regarding our ongoing {industry} project.\n\n[Main content based on specific context would go here]\n\nPlease let me know if you have any questions or need clarification on any points.\n\nBest regards,\n[Your name]\n\n---\n\nWould you like me to adjust the tone, add specific details, or make any other changes?"
            }
        ]
    
    elif scenario == "meeting_prep":
        meeting = random.choice(MEETING_TYPES)
        prompts = [
            f"Help me prepare for a {meeting} with the {role}",
            f"I have a {meeting} tomorrow - what should I prepare?",
            f"Need an agenda for our {meeting}",
            f"Preparing for {meeting} with {industry} team",
            f"What to cover in {meeting} with {role}?",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"I'll help you prepare for your {meeting}. Let me check your calendar for context.",
                "tool_calls": [{
                    "tool": "calendar_check",
                    "input": {},
                    "output": {"events": [{"title": f"{meeting.capitalize()} - {industry} project", "time": "Tomorrow 2:00 PM", "attendees": [role, "team"]}]}
                }]
            },
            {
                "role": "assistant",
                "content": f"Here's a preparation checklist for your {meeting}:\n\n**Agenda:**\n1. Previous action items review\n2. Current progress update\n3. Blockers and dependencies\n4. Next sprint/week planning\n5. Action items assignment\n\n**Materials to prepare:**\n- Progress dashboard/screenshots\n- Updated timeline\n- Resource requirements\n- Questions for {role}\n\n**Expected outcomes:**\n- Clear next steps\n- Assigned owners\n- Agreed timeline\n\nWould you like me to draft specific talking points for any of these items?"
            }
        ]
    
    else:  # market_research or proposal
        prompts = [
            f"Research the {industry} market for our proposal",
            f"I need competitive analysis for {industry}",
            f"Help me write a proposal for a {industry} client",
            f"What's the market size for {industry}?",
            f"Draft a business case for {industry} expansion",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"I'll help you research the {industry} market.",
                "tool_calls": [{
                    "tool": "web_search",
                    "input": {"query": f"{industry} market size 2025 trends analysis"},
                    "output": {"results": [
                        {"title": f"{industry} Market Report 2025", "snippet": f"The {industry} market is valued at $XXB with XX% CAGR..."},
                        {"title": f"{industry} Industry Trends", "snippet": "Key trends include AI integration, automation..."}
                    ]}
                }]
            },
            {
                "role": "assistant",
                "content": f"Based on my research, here are key insights for the {industry} market:\n\n**Market Overview:**\n- Significant growth potential\n- Increasing adoption of technology\n- Competitive landscape includes established players and startups\n\n**Key Trends:**\n- Digital transformation acceleration\n- Customer experience focus\n- Data-driven decision making\n\n**Recommendations:**\n- Position as technology-forward solution\n- Emphasize ROI and efficiency gains\n- Target mid-market segment initially\n\nWould you like me to draft a proposal incorporating these insights?"
            }
        ]
    
    return {
        "id": conv_id,
        "category": "domain-specific",
        "subcategory": "business",
        "difficulty": difficulty,
        "description": f"Business ({conv_id}): {scenario} for {industry}",
        "turns": turns,
        "expected_behaviors": [
            "Agent should provide professional business communication",
            "Agent should understand industry context",
            "Agent should offer actionable recommendations"
        ],
        "eval_criteria": {
            "professional_tone": True,
            "industry_aware": True,
            "actionable_output": True
        }
    }

def generate_productivity_conversation(conv_id, difficulty):
    """Generate personal productivity domain conversation."""
    scenarios = ["calendar_management", "task_planning", "reminders", "time_blocking"]
    scenario = random.choice(scenarios)
    
    if scenario == "calendar_management":
        prompts = [
            "What's on my calendar for today?",
            "Find a time for a team meeting this week",
            "When am I free tomorrow?",
            "Check my calendar for conflicts",
            "Schedule focus time for deep work",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": "Let me check your calendar.",
                "tool_calls": [{
                    "tool": "calendar_check",
                    "input": {},
                    "output": {"events": [
                        {"title": "Standup", "time": "9:00 AM", "duration": 30},
                        {"title": "Client call", "time": "11:00 AM", "duration": 60},
                        {"title": "Lunch", "time": "12:30 PM", "duration": 45},
                        {"title": "Team meeting", "time": "3:00 PM", "duration": 60}
                    ]}
                }]
            },
            {
                "role": "assistant",
                "content": "Here's your schedule today:\n\n- **9:00 AM** - Standup (30 min)\n- **11:00 AM** - Client call (1 hour)\n- **12:30 PM** - Lunch (45 min)\n- **3:00 PM** - Team meeting (1 hour)\n\n**Free blocks:**\n- 9:30-11:00 AM (1.5 hours)\n- 1:15-3:00 PM (1.75 hours)\n- After 4:00 PM\n\nYou have 2 good blocks for focused work. Would you like me to suggest how to use them?"
            }
        ]
    
    elif scenario == "task_planning":
        prompts = [
            "Help me plan my week",
            "I have too many tasks - how do I prioritize?",
            "Create a plan for launching this feature",
            "Break down this project into manageable tasks",
            "I need a productivity system recommendation",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": "I'll help you plan. Let me understand your current commitments first.",
                "tool_calls": [{
                    "tool": "calendar_check",
                    "input": {},
                    "output": {"events": [
                        {"title": "Sprint planning", "time": "Monday 10:00 AM"},
                        {"title": "Demo", "time": "Friday 2:00 PM"}
                    ]}
                }]
            },
            {
                "role": "user", "content": "I need to finish the API integration, write documentation, and fix 3 bugs."},
            {
                "role": "assistant",
                "content": "Based on your calendar and tasks, here's a suggested weekly plan:\n\n**Monday:**\n- Morning: Sprint planning\n- Afternoon: Start API integration (highest priority)\n\n**Tuesday-Wednesday:**\n- Focus: Complete API integration\n- Buffer: 1 bug fix if blocked\n\n**Thursday:**\n- Morning: Fix remaining bugs\n- Afternoon: Documentation (can be compressed if needed)\n\n**Friday:**\n- Morning: Final polish + prep for demo\n- Afternoon: Demo\n\n**Prioritization rationale:** API integration has most dependencies, docs can be done in parallel if needed."
            }
        ]
    
    else:  # reminders or time_blocking
        prompts = [
            "Set up a reminder system for code reviews",
            "Help me time-block my day",
            "I keep missing standups - how to fix this?",
            "Create a daily routine template",
            "How should I batch my meetings?",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": "I'll help you set up a better system. Here's a time-blocking template:\n\n**Deep Work Blocks (90 min):**\n- 8:00-9:30 AM: Most important task\n- 1:00-2:30 PM: Secondary deep work\n\n**Meeting Blocks:**\n- 10:00-12:00 AM: Meetings/calls\n- 4:00-5:00 PM: Email and admin\n\n**Buffers:**\n- 9:30-10:00 AM: Transition\n- 12:00-1:00 PM: Lunch\n- 2:30-3:00 PM: Break\n\n**Reminders:**\n- Set phone alarm 5 min before standup\n- Calendar notification for code review deadlines\n- End-of-day 15 min planning session\n\nWould you like me to adjust this based on your chronotype (morning/evening person)?"
            }
        ]
    
    return {
        "id": conv_id,
        "category": "domain-specific",
        "subcategory": "personal-productivity",
        "difficulty": difficulty,
        "description": f"Productivity ({conv_id}): {scenario}",
        "turns": turns,
        "expected_behaviors": [
            "Agent should provide practical productivity advice",
            "Agent should consider user's existing commitments",
            "Agent should suggest sustainable systems"
        ],
        "eval_criteria": {
            "practical_advice": True,
            "personalized_recommendations": True,
            "actionable_steps": True
        }
    }

def generate_creative_conversation(conv_id, difficulty):
    """Generate creative domain conversation."""
    scenarios = ["writing", "brainstorming", "editing", "content_creation"]
    scenario = random.choice(scenarios)
    project = random.choice(CREATIVE_PROJECTS)
    
    if scenario == "writing":
        prompts = [
            f"Help me write a {project} about {random.choice(RESEARCH_TOPICS)}",
            f"I need to draft a {project} for our product",
            f"Write a compelling {project} intro",
            f"Can you help with {project} structure?",
            f"I need {project} ideas for our blog",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"I'll help you with your {project}. Let's start with your goals and audience."
            },
            {
                "role": "user", "content": "Target audience is technical professionals, goal is to drive engagement."},
            {
                "role": "assistant",
                "content": f"Here's a draft opening for your {project}:\n\n---\n\n**The Hidden Cost of Complexity**\n\nEvery line of code you write today is a line you'll maintain tomorrow. In our rush to ship features, we often forget that simplicity isn't just elegant—it's economical.\n\nConsider this: teams spend 70% of their time reading code, not writing it. Yet we optimize for the writer, not the reader.\n\n[Continue with main content...]\n\n---\n\n**Structure suggestions:**\n1. Hook with a surprising statistic\n2. Problem statement with relatable pain\n3. Solution with concrete examples\n4. Call to action\n\nWant me to develop any section further or adjust the tone?"
            }
        ]
    
    elif scenario == "brainstorming":
        prompts = [
            f"Brainstorm ideas for a {project}",
            f"I need creative angles for {random.choice(INDUSTRIES)} content",
            f"Help me come up with {project} concepts",
            f"What are some unique approaches to {project}?",
            f"Generate ideas for our {random.choice(INDUSTRIES)} campaign",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"Here are 10 creative angles for your {project}:\n\n1. **The Contrarian Take** - Challenge conventional wisdom in your industry\n2. **Behind the Scenes** - Show the messy reality of building something\n3. **Customer Journey** - Follow one user's transformation\n4. **Data Story** - Visualize surprising trends\n5. **Expert Roundup** - Curate diverse perspectives\n6. **Myth Busting** - Debunk common misconceptions\n7. **Future Vision** - Paint a picture of what's coming\n8. **Case Study Deep Dive** - Detailed analysis of one success\n9. **Comparison Framework** - Help readers make decisions\n10. **Personal Narrative** - Share your own learning journey\n\nWhich resonates most with your goals? I can expand on any of these."
            }
        ]
    
    else:  # editing or content_creation
        content_type = random.choice(WRITING_TYPES)
        prompts = [
            f"Edit this {content_type} for clarity",
            f"Help me improve this {content_type}",
            f"Make this {content_type} more engaging",
            f"I need feedback on my {content_type}",
            f"Polish this {content_type} draft",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": "Please share the content you'd like me to review.",
                "tool_calls": [{
                    "tool": "file_read",
                    "input": {"path": "draft.md"},
                    "output": {"content": "# Draft\n\nOur product is really good. It has many features that help users do things faster. We think you will like it. Contact us to learn more.", "exists": True}
                }]
            },
            {
                "role": "assistant",
                "content": "Here's my edit with improvements:\n\n---\n\n**Original Issues:**\n- Vague claims ('really good', 'many features')\n- Passive voice\n- Weak call to action\n\n**Revised Version:**\n\nReduce workflow friction by 40% with automated task orchestration. Join 10,000+ teams who've eliminated manual handoffs.\n\n**[Start free trial →]**\n\n---\n\n**Key changes:**\n1. Specific metric (40% reduction)\n2. Concrete benefit (eliminate manual work)\n3. Social proof (10,000+ teams)\n4. Clear CTA\n\nWould you like me to adjust the tone or focus on different benefits?"
            }
        ]
    
    return {
        "id": conv_id,
        "category": "domain-specific",
        "subcategory": "creative",
        "difficulty": difficulty,
        "description": f"Creative ({conv_id}): {scenario} for {project}",
        "turns": turns,
        "expected_behaviors": [
            "Agent should provide creative inspiration",
            "Agent should give constructive feedback",
            "Agent should help refine ideas"
        ],
        "eval_criteria": {
            "creative_suggestions": True,
            "constructive_feedback": True,
            "audience_aware": True
        }
    }

def generate_research_conversation(conv_id, difficulty):
    """Generate technical research domain conversation."""
    scenarios = ["paper_summary", "tech_comparison", "deep_dive", "literature_review"]
    scenario = random.choice(scenarios)
    topic = random.choice(RESEARCH_TOPICS)
    
    if scenario == "paper_summary":
        prompts = [
            f"Summarize the latest paper on {topic}",
            f"What does recent research say about {topic}?",
            f"I need to understand {topic} research",
            f"Break down this {topic} paper for me",
            f"Key findings from {topic} studies?",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"I'll search for recent research on {topic}.",
                "tool_calls": [{
                    "tool": "web_search",
                    "input": {"query": f"{topic} paper 2025 arxiv research"},
                    "output": {"results": [
                        {"title": f"Advances in {topic}", "url": f"https://arxiv.org/abs/{topic.replace(' ', '')}", "snippet": f"Novel approach to {topic} achieves 15% improvement..."}
                    ]}
                }]
            },
            {
                "role": "assistant",
                "content": f"Let me fetch the full paper.",
                "tool_calls": [{
                    "tool": "web_fetch",
                    "input": {"url": f"https://arxiv.org/abs/{topic.replace(' ', '')}"},
                    "output": {"content": f"# {topic} Research Paper\n\n## Abstract\nWe propose a novel approach...\n\n## Key Results\n- 15% performance improvement\n- 30% reduction in latency\n- Scales to 100B parameters", "status": "success"}
                }]
            },
            {
                "role": "assistant",
                "content": f"**Summary: Advances in {topic}**\n\n**Key Innovation:**\nNew architecture that improves efficiency while maintaining accuracy\n\n**Results:**\n- 15% performance improvement over baseline\n- 30% latency reduction\n- Scalable to 100B+ parameters\n\n**Implications:**\nThis could enable more efficient deployment of large models at lower cost. The technique is particularly relevant for real-time applications.\n\n**Limitations:**\n- Evaluated on limited datasets\n- Training instability reported\n- Reproducibility concerns\n\nWould you like me to compare this with previous approaches?"
            }
        ]
    
    elif scenario == "tech_comparison":
        tech_a, tech_b = random.sample(["Transformer", "RNN", "CNN", "GNN", "Diffusion", "GAN", "VAE", "Mamba"], 2)
        prompts = [
            f"Compare {tech_a} vs {tech_b} for {topic}",
            f"Should I use {tech_a} or {tech_b}?",
            f"What's the difference between {tech_a} and {tech_b}?",
            f"{tech_a} vs {tech_b} - which is better for {topic}?",
            f"Trade-offs: {tech_a} or {tech_b}?",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"Let me research the latest comparisons between {tech_a} and {tech_b}.",
                "tool_calls": [{
                    "tool": "web_search",
                    "input": {"query": f"{tech_a} vs {tech_b} benchmark comparison 2025"},
                    "output": {"results": [
                        {"title": f"{tech_a} vs {tech_b} Benchmarks", "snippet": f"{tech_a} excels at X, while {tech_b} is better at Y..."}
                    ]}
                }]
            },
            {
                "role": "assistant",
                "content": f"**{tech_a} vs {tech_b} Comparison**\n\n| Aspect | {tech_a} | {tech_b} |\n|--------|----------|----------|\n| Performance | High accuracy | Faster inference |\n| Training cost | Expensive | Moderate |\n| Scalability | Excellent | Good |\n| Interpretability | Lower | Higher |\n\n**Use {tech_a} when:**\n- Maximum accuracy is priority\n- Compute budget allows\n- Working with large datasets\n\n**Use {tech_b} when:**\n- Latency matters\n- Resource constrained\n- Need interpretable results\n\n**Recommendation:** Start with {tech_b} for prototyping, migrate to {tech_a} if accuracy requirements demand it."
            }
        ]
    
    else:  # deep_dive or literature_review
        prompts = [
            f"Explain {topic} like I'm a senior engineer",
            f"Deep dive into {topic}",
            f"How does {topic} actually work?",
            f"Technical overview of {topic}",
            f"State of {topic} research",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"I'll provide a technical deep dive into {topic}. Let me gather the latest research."
            },
            {
                "role": "user", "content": "Focus on implementation details and practical considerations."},
            {
                "role": "assistant",
                "content": f"**{topic}: Technical Deep Dive**\n\n**Core Mechanism:**\nAt its foundation, {topic} relies on [technical explanation of key algorithm/components].\n\n**Implementation Considerations:**\n\n1. **Memory Management**\n   - Requires ~4x model size in VRAM during training\n   - Gradient checkpointing can reduce to ~2x with 30% slowdown\n\n2. **Numerical Stability**\n   - Use mixed precision (bf16 recommended over fp16)\n   - Gradient clipping at 1.0 prevents divergence\n\n3. **Scaling Properties**\n   - O(n log n) attention complexity\n   - Sequence length limited by memory, not compute\n\n**Production Pitfalls:**\n- Cold start latency (~2s for model loading)\n- Batch sizing critical for throughput\n- Watch for tokenization edge cases\n\nWant me to elaborate on any specific aspect?"
            }
        ]
    
    return {
        "id": conv_id,
        "category": "domain-specific",
        "subcategory": "technical-research",
        "difficulty": difficulty,
        "description": f"Research ({conv_id}): {scenario} on {topic}",
        "turns": turns,
        "expected_behaviors": [
            "Agent should provide accurate technical information",
            "Agent should cite sources where applicable",
            "Agent should explain complex concepts clearly"
        ],
        "eval_criteria": {
            "technical_accuracy": True,
            "clear_explanation": True,
            "research_based": True
        }
    }

def generate_data_analysis_conversation(conv_id, difficulty):
    """Generate data analysis domain conversation."""
    scenarios = ["trend_analysis", "anomaly_detection", "visualization", "insights"]
    scenario = random.choice(scenarios)
    data_format = random.choice(DATA_FORMATS)
    analysis_type = random.choice(ANALYSIS_TYPES)
    
    if scenario == "trend_analysis":
        prompts = [
            f"Analyze trends in this {data_format} data",
            f"What patterns do you see in our {analysis_type} data?",
            f"Help me understand {analysis_type} trends",
            f"Identify trends from our {data_format} export",
            f"What's changing in our {analysis_type} metrics?",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": "I'll analyze your data. Let me read the file.",
                "tool_calls": [{
                    "tool": "file_read",
                    "input": {"path": f"data/metrics.{data_format.lower()}"},
                    "output": {"content": "date,users,revenue,errors\n2024-01,1000,5000,12\n2024-02,1200,6200,15\n2024-03,1450,7800,18\n2024-04,1800,9500,22\n2024-05,2200,12000,25", "exists": True}
                }]
            },
            {
                "role": "assistant",
                "content": f"**Trend Analysis Results**\n\n**Key Findings:**\n\n1. **Growth Trajectory**\n   - Users: 120% growth (1000→2200)\n   - Revenue: 140% growth ($5K→$12K)\n   - Revenue per user increasing: $5 → $5.45\n\n2. **Error Rate Concern**\n   - Errors growing faster than users (108% vs 120%)\n   - Error rate: 1.2% → 1.1% (actually improving!)\n\n3. **Seasonality**\n   - Steady month-over-month growth\n   - No obvious seasonal dips\n\n**Recommendations:**\n- Invest in infrastructure (revenue justifies it)\n- Analyze cohort retention by signup month\n- Investigate error sources despite improving rate\n\nWant me to dig into any specific metric?"
            }
        ]
    
    elif scenario == "anomaly_detection":
        prompts = [
            f"Find anomalies in our {data_format} data",
            f"Something looks off in the {analysis_type} data",
            f"Detect outliers in this {data_format} file",
            f"Why did our metrics spike yesterday?",
            f"Investigate this data anomaly",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": "I'll analyze the data for anomalies.",
                "tool_calls": [{
                    "tool": "file_read",
                    "input": {"path": f"logs/daily_stats.{data_format.lower()}"},
                    "output": {"content": "day,requests,latency,errors\nMon,10000,120,50\nTue,10500,115,52\nWed,9800,118,48\nThu,30000,450,800\nFri,11000,122,55", "exists": True}
                }]
            },
            {
                "role": "assistant",
                "content": f"**Anomaly Detected: Thursday**\n\n**Spike Metrics:**\n- Requests: 10K → 30K (200% increase)\n- Latency: 120ms → 450ms (275% increase)\n- Errors: 50 → 800 (1500% increase)\n\n**Root Cause Analysis:**\n\n1. **Traffic Pattern** suggests either:\n   - DDoS attack\n   - Viral content/feature\n   - Crawler/bot activity\n   - Marketing campaign\n\n2. **Latency/Error Correlation** indicates:\n   - System overload (not code issue)\n   - Database connection pool exhaustion likely\n   - Possible cascade failure\n\n**Immediate Actions:**\n- Check application logs for 4pm Thursday\n- Review CDN/WAF logs for traffic source\n- Verify database CPU/connection metrics\n\nWant me to help investigate the source of the traffic spike?"
            }
        ]
    
    else:  # visualization or insights
        prompts = [
            f"How should I visualize this {data_format} data?",
            f"What insights can you extract from our {analysis_type}?",
            f"Help me create a dashboard for {analysis_type}",
            f"Best way to present {analysis_type} results?",
            f"Generate insights from this {data_format} file",
        ]
        user_msg = random.choice(prompts)
        
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"I'll help you visualize and extract insights from your {analysis_type} data.",
                "tool_calls": [{
                    "tool": "file_read",
                    "input": {"path": f"exports/{analysis_type.replace(' ', '_')}.{data_format.lower()}"},
                    "output": {"content": "segment,conversion_rate,ltv,cac\nEnterprise,15%,$5000,$800\nMid-market,8%,$1200,$200\nSMB,3%,$300,$50\nFreemium,1%,$50,$10", "exists": True}
                }]
            },
            {
                "role": "assistant",
                "content": f"**Visualization Recommendations for {analysis_type}**\n\n**Chart Types:**\n\n1. **Funnel View** (Sankey/Waterfall)\n   - Show conversion progression\n   - Highlight biggest drop-offs\n\n2. **Scatter Plot: CAC vs LTV**\n   - X-axis: Customer Acquisition Cost\n   - Y-axis: Lifetime Value\n   - Bubble size: Volume\n   - Quadrant lines at LTV/CAC = 3\n\n3. **ROI Heatmap**\n   - LTV/CAC ratio by segment\n   - Color: Green (>3), Yellow (2-3), Red (<2)\n\n**Key Insights:**\n- Enterprise: Best unit economics (6.25x ROI)\n- Freemium: Low conversion but scalable\n- Mid-market: Sweet spot for growth\n\n**Dashboard Layout:**\nTop: KPI cards (overall conversion, avg LTV)\nMiddle: Funnel + scatter side-by-side\nBottom: Segment breakdown table\n\nWant specific implementation code for any of these?"
            }
        ]
    
    return {
        "id": conv_id,
        "category": "domain-specific",
        "subcategory": "data-analysis",
        "difficulty": difficulty,
        "description": f"Data analysis ({conv_id}): {scenario} on {analysis_type}",
        "turns": turns,
        "expected_behaviors": [
            "Agent should identify meaningful patterns",
            "Agent should suggest appropriate visualizations",
            "Agent should provide actionable insights"
        ],
        "eval_criteria": {
            "pattern_recognition": True,
            "actionable_insights": True,
            "appropriate_visualizations": True
        }
    }

def generate_conversations():
    """Generate all 200 domain-specific conversations."""
    conversations = []
    conv_num = 1
    
    # Get difficulty distribution
    difficulties = get_difficulty()
    diff_idx = 0
    
    # Generate for each subcategory
    generators = {
        "software-development": generate_software_dev_conversation,
        "business": generate_business_conversation,
        "personal-productivity": generate_productivity_conversation,
        "creative": generate_creative_conversation,
        "technical-research": generate_research_conversation,
        "data-analysis": generate_data_analysis_conversation,
    }
    
    for subcategory, count in CATEGORIES.items():
        generator = generators[subcategory]
        for _ in range(count):
            conv_id = generate_id("conv-ds", conv_num)
            difficulty = difficulties[diff_idx % len(difficulties)]
            conversation = generator(conv_id, difficulty)
            conversations.append(conversation)
            conv_num += 1
            diff_idx += 1
    
    return conversations

def main():
    conversations = generate_conversations()
    
    # Write to file
    output_path = "/home/lars/xithing/contextpatterns-content/synthetic-eval/dataset/domain-specific.jsonl"
    with open(output_path, 'w') as f:
        for conv in conversations:
            f.write(json.dumps(conv) + '\n')
    
    print(f"Generated {len(conversations)} conversations")
    print(f"Written to {output_path}")
    
    # Print stats
    subcategory_counts = {}
    difficulty_counts = {}
    for conv in conversations:
        sub = conv["subcategory"]
        diff = conv["difficulty"]
        subcategory_counts[sub] = subcategory_counts.get(sub, 0) + 1
        difficulty_counts[diff] = difficulty_counts.get(diff, 0) + 1
    
    print("\nSubcategory distribution:")
    for sub, count in sorted(subcategory_counts.items()):
        print(f"  {sub}: {count}")
    
    print("\nDifficulty distribution:")
    for diff, count in sorted(difficulty_counts.items()):
        print(f"  {diff}: {count}")

if __name__ == "__main__":
    main()
