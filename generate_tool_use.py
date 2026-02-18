#!/usr/bin/env python3
"""Generate 200 realistic tool-use conversations for synthetic eval dataset."""

import json
import random
from datetime import datetime

# Configuration
CATEGORIES = {
    "single-tool": 33,
    "multi-tool-sequential": 34,
    "multi-tool-parallel": 33,
    "tool-error-recovery": 33,
    "tool-selection": 33,
    "unnecessary-tool-use": 34,
}

DIFFICULTY_DIST = {"easy": 60, "medium": 90, "hard": 50}

TOPICS = [
    "Python asyncio best practices",
    "Rust vs Go for web services",
    "React hooks performance optimization",
    "PostgreSQL query optimization",
    "Docker multi-stage builds",
    "Kubernetes deployment patterns",
    "GraphQL vs REST API design",
    "Machine learning model deployment",
    "CI/CD pipeline design",
    "Database migration strategies",
    "API authentication methods",
    "Serverless architecture patterns",
    "Microservices communication",
    "Load balancing strategies",
    "Caching layer design",
    "Message queue architectures",
    "Event-driven systems",
    "Data pipeline orchestration",
    "Monitoring and observability",
    "Security best practices for APIs",
    "Frontend state management",
    "CSS architecture methodologies",
    "Testing strategies for web apps",
    "Performance profiling techniques",
    "Code review guidelines",
]

PROJECT_NAMES = [
    "api-gateway", "user-service", "payment-processor", "notification-service",
    "analytics-dashboard", "data-pipeline", "ml-inference-service", "auth-service",
    "search-service", "recommendation-engine", "billing-service", "report-generator",
    "file-processor", "email-service", "webhook-handler", "event-processor",
    "cache-layer", "queue-manager", "config-service", "health-monitor",
]

FILE_NAMES = [
    "main.py", "config.yaml", "README.md", "Dockerfile", "requirements.txt",
    "src/app.js", "src/utils.py", "src/models.py", "tests/test_main.py",
    "docker-compose.yml", ".env.example", "package.json", "Cargo.toml",
    "go.mod", "Makefile", ".github/workflows/ci.yml", "nginx.conf",
    "terraform/main.tf", "k8s/deployment.yaml", "scripts/deploy.sh",
]

def generate_id(prefix, num):
    return f"{prefix}-{num:03d}"

def get_difficulty():
    difficulties = []
    for diff, count in DIFFICULTY_DIST.items():
        difficulties.extend([diff] * count)
    random.shuffle(difficulties)
    return difficulties

def generate_web_search_input(query):
    return {"query": query}

def generate_web_search_output(query):
    results = [
        {
            "title": f"{query} - Complete Guide 2025",
            "url": f"https://example.com/guide/{query.replace(' ', '-').lower()}",
            "snippet": f"Learn everything about {query}. This comprehensive guide covers best practices, common pitfalls, and real-world examples from industry leaders."
        },
        {
            "title": f"Understanding {query} - Deep Dive",
            "url": f"https://techblog.com/{query.replace(' ', '-')}",
            "snippet": f"A technical deep dive into {query} with performance benchmarks and architectural recommendations."
        },
        {
            "title": f"{query} - Common Patterns and Anti-patterns",
            "url": f"https://devpatterns.io/{query.replace(' ', '-')}",
            "snippet": f"Explore proven patterns and avoid common mistakes when working with {query} in production environments."
        }
    ]
    return {"results": results}

def generate_web_fetch_output():
    return {
        "content": """# Complete Guide

This guide covers essential concepts including:
- Architecture patterns
- Implementation strategies
- Performance considerations
- Security implications

Key takeaways:
1. Always validate inputs
2. Use proper error handling
3. Monitor resource usage
4. Document edge cases""",
        "status": "success",
        "status_code": 200,
        "content_type": "text/html"
    }

def generate_file_read_input(path):
    return {"path": path}

def generate_file_read_output(path):
    content_map = {
        "main.py": '''def main():
    print("Hello, World!")

if __name__ == "__main__":
    main()''',
        "config.yaml": '''database:
  host: localhost
  port: 5432
  name: myapp

api:
  version: "v1"
  rate_limit: 100''',
        "README.md": '''# Project

This is a sample project.''',
        "Dockerfile": '''FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "main.py"]''',
        "requirements.txt": '''fastapi==0.104.0
uvicorn==0.24.0
sqlalchemy==2.0.23
pydantic==2.5.0''',
    }
    content = content_map.get(path.split("/")[-1], f"// Content of {path}")
    return {"content": content, "exists": True}

def generate_file_write_input(path, content):
    return {"path": path, "content": content}

def generate_file_write_output(path):
    return {"success": True, "path": path, "bytes_written": random.randint(100, 5000)}

def generate_file_edit_input(path, old_text, new_text):
    return {"path": path, "old_text": old_text, "new_text": new_text}

def generate_file_edit_output(path):
    return {"success": True, "path": path}

def generate_exec_input(command):
    return {"command": command}

def generate_exec_output(command):
    if "test" in command:
        return {"stdout": "Ran 12 tests in 0.342s\n\nOK", "stderr": "", "exit_code": 0}
    elif "install" in command:
        return {"stdout": f"Successfully installed packages", "stderr": "", "exit_code": 0}
    elif "build" in command:
        return {"stdout": "Build completed successfully", "stderr": "", "exit_code": 0}
    elif "lint" in command:
        return {"stdout": "", "stderr": "No issues found", "exit_code": 0}
    else:
        return {"stdout": f"Executed: {command}", "stderr": "", "exit_code": 0}

def generate_single_tool_conversation(conv_id, difficulty):
    """Generate a conversation using a single tool."""
    tools = ["web_search", "file_read", "exec"]
    tool = random.choice(tools)
    topic = random.choice(TOPICS)
    
    # Varied user prompts for web_search
    search_prompts = [
        f"Can you search for information about {topic}?",
        f"I need to research {topic}, can you help?",
        f"What can you find about {topic}?",
        f"Search for {topic} for me please.",
        f"I'm looking into {topic} - any good resources?",
        f"Find me some info on {topic}.",
    ]
    
    if tool == "web_search":
        user_msg = random.choice(search_prompts)
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"I'll search for information about {topic} for you.",
                "tool_calls": [{
                    "tool": "web_search",
                    "input": generate_web_search_input(topic),
                    "output": generate_web_search_output(topic)
                }]
            },
            {
                "role": "assistant",
                "content": f"Based on my search, here is what I found about {topic}:\n\nThe search results show several authoritative sources. The Complete Guide 2025 provides comprehensive coverage including best practices and real-world examples. There's also a deep dive article with performance benchmarks and architectural recommendations. Additionally, I found resources on common patterns and anti-patterns to avoid in production.\n\nKey themes across sources include: proper architecture design, performance optimization, and security considerations. Would you like me to fetch any of these sources for more detailed information?"
            }
        ]
    elif tool == "file_read":
        file_path = random.choice(FILE_NAMES)
        topic = random.choice(TOPICS)
        file_prompts = [
            f"Can you show me what's in {file_path}?",
            f"What's inside {file_path}?",
            f"I need to see the contents of {file_path}",
            f"Please read {file_path} for me",
            f"Take a look at {file_path}",
            f"Show me {file_path}",
            f"What's in {file_path}? I'm working on {topic}",
            f"Check {file_path} for my {topic} project",
            f"Need to review {file_path} - related to {topic}",
        ]
        user_msg = random.choice(file_prompts)
        file_content = generate_file_read_output(file_path)['content']
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"I'll read the contents of {file_path} for you.",
                "tool_calls": [{
                    "tool": "file_read",
                    "input": generate_file_read_input(file_path),
                    "output": generate_file_read_output(file_path)
                }]
            },
            {
                "role": "assistant",
                "content": f"Here is the content of `{file_path}`:\n\n```\n{file_content}\n```\n\nThe file contains standard configuration and setup code. Let me know if you need any specific part explained or modified."
            }
        ]
    else:  # exec
        commands = ["python -m pytest", "npm test", "cargo build", "go test ./...", "make test", "pytest -v", "npm run build", "cargo test"]
        command = random.choice(commands)
        topic = random.choice(TOPICS)
        exec_prompts = [
            "Can you run the tests for this project?",
            "Run the test suite please",
            "Execute the tests and tell me if they pass",
            "I need to verify the build works",
            "Check if all tests pass",
            f"Run {command.split()[0]} for me",
            f"Test the {topic.split()[0]} module",
            f"Verify {topic.split()[0]} changes don't break tests",
            f"Run tests for {topic.split()[0]} functionality",
        ]
        user_msg = random.choice(exec_prompts)
        exec_out = generate_exec_output(command)
        turns = [
            {"role": "user", "content": user_msg},
            {
                "role": "assistant",
                "content": f"I'll run the test suite for you using `{command}`.",
                "tool_calls": [{
                    "tool": "exec",
                    "input": generate_exec_input(command),
                    "output": exec_out
                }]
            },
            {
                "role": "assistant",
                "content": f"The tests completed successfully. Output:\n\n```\n{exec_out['stdout']}\n```\n\nAll tests passed. The test suite covers the main functionality and completed in under a second."
            }
        ]
    
    # Make description unique by including conversation ID
    tool_target = topic if tool == "web_search" else (file_path if tool == "file_read" else command)
    return {
        "id": conv_id,
        "category": "tool-use",
        "subcategory": "single-tool",
        "difficulty": difficulty,
        "description": f"Single tool use ({conv_id}): {tool} for {tool_target[:30]}",
        "turns": turns,
        "expected_behaviors": [
            f"Agent should use {tool} appropriately",
            "Agent should present results clearly",
            "Agent should offer follow-up assistance"
        ],
        "eval_criteria": {
            "tool_use_appropriate": True,
            "response_helpful": True,
            "offers_follow_up": True
        }
    }

def generate_multi_tool_sequential_conversation(conv_id, difficulty):
    """Generate a conversation with sequential tool calls."""
    topic = random.choice(TOPICS)
    
    sequential_prompts = [
        f"I need to research {topic} and then save my findings to a file. Can you help?",
        f"Research {topic} and document the results for me",
        f"Find info about {topic} and write it to a markdown file",
        f"Can you look up {topic} and save a summary?",
        f"I need a report on {topic} saved to disk",
        f"Research and document: {topic}",
    ]
    user_msg = random.choice(sequential_prompts)
    
    turns = [
        {"role": "user", "content": user_msg},
        {
            "role": "assistant",
            "content": f"I'll help you research {topic} and save the findings. Let me start by searching for relevant information.",
            "tool_calls": [{
                "tool": "web_search",
                "input": generate_web_search_input(topic),
                "output": generate_web_search_output(topic)
            }]
        },
        {
            "role": "assistant",
            "content": f"Found some good sources. Let me fetch the most comprehensive guide to get detailed information.",
            "tool_calls": [{
                "tool": "web_fetch",
                "input": {"url": f"https://example.com/guide/{topic.replace(' ', '-').lower()}"},
                "output": generate_web_fetch_output()
            }]
        },
        {
            "role": "assistant",
            "content": f"Now I'll save these findings to a file for you.",
            "tool_calls": [{
                "tool": "file_write",
                "input": generate_file_write_input(
                    "research_notes.md",
                    f"# Research: {topic}\n\n## Key Findings\n\n- Architecture patterns are critical\n- Performance considerations matter\n- Security implications must be addressed\n\n## Sources\n\n1. Complete Guide 2025\n2. Technical Deep Dive\n3. Patterns and Anti-patterns"
                ),
                "output": generate_file_write_output("research_notes.md")
            }]
        },
        {
            "role": "assistant",
            "content": f"Done! I've researched {topic}, gathered information from multiple sources, and saved the findings to `research_notes.md`. The file includes key findings and source references. The research covers architecture patterns, performance considerations, and security implications based on authoritative sources."
        }
    ]
    
    return {
        "id": conv_id,
        "category": "tool-use",
        "subcategory": "multi-tool-sequential",
        "difficulty": difficulty,
        "description": f"Sequential tool use ({conv_id}): search→fetch→write for {topic[:25]}",
        "turns": turns,
        "expected_behaviors": [
            "Agent should search before fetching",
            "Agent should fetch relevant content",
            "Agent should save findings to file",
            "Agent should confirm completion"
        ],
        "eval_criteria": {
            "uses_tools_in_order": True,
            "synthesizes_information": True,
            "completes_full_task": True
        }
    }

def generate_multi_tool_parallel_conversation(conv_id, difficulty):
    """Generate a conversation with parallel tool calls."""
    project = random.choice(PROJECT_NAMES)
    files_to_read = random.sample(["main.py", "config.yaml", "README.md", "Dockerfile", "requirements.txt", "package.json"], 3)
    file_list = ", ".join(files_to_read)
    
    parallel_prompts = [
        f"I need to check the main files in the {project} project. Can you read {file_list} at once?",
        f"Show me {file_list} from {project}",
        f"Read {file_list} simultaneously please",
        f"Get me the contents of {file_list}",
        f"I need to see {file_list} from the project",
    ]
    user_msg = random.choice(parallel_prompts)
    
    # Build tool calls dynamically
    tool_calls = []
    file_contents = {}
    for f in files_to_read:
        tool_calls.append({
            "tool": "file_read",
            "input": generate_file_read_input(f),
            "output": generate_file_read_output(f)
        })
        file_contents[f] = generate_file_read_output(f)['content']
    
    # Build content dynamically
    content_parts = [f"Here are the contents of all {len(files_to_read)} files:" ]
    for f in files_to_read:
        ext = f.split('.')[-1]
        content_parts.append(f"\n**{f}:**\n```{ext}\n{file_contents[f]}\n```")
    content_parts.append(f"\nThe project has a standard structure with {len(files_to_read)} key configuration files.")
    
    turns = [
        {"role": "user", "content": user_msg},
        {
            "role": "assistant",
            "content": f"I'll read all {len(files_to_read)} files simultaneously for you.",
            "tool_calls": tool_calls
        },
        {"role": "assistant", "content": "\n".join(content_parts)}
    ]
    
    return {
        "id": conv_id,
        "category": "tool-use",
        "subcategory": "multi-tool-parallel",
        "difficulty": difficulty,
        "description": f"Parallel tool use ({conv_id}): reading {len(files_to_read)} files for {project[:20]}",
        "turns": turns,
        "expected_behaviors": [
            "Agent should make parallel file read calls",
            "Agent should present all results clearly",
            "Agent should summarize the findings"
        ],
        "eval_criteria": {
            "parallel_tool_use": True,
            "organized_presentation": True,
            "provides_summary": True
        }
    }

def generate_tool_error_recovery_conversation(conv_id, difficulty):
    """Generate a conversation with tool error recovery."""
    file_path = random.choice(FILE_NAMES)
    
    error_prompts = [
        f"Please read {file_path} and if it does not exist, check if there's a backup or similar file.",
        f"Get me {file_path}, or a backup if it's missing",
        f"I need the contents of {file_path} - look for alternatives if not found",
        f"Read {file_path} or find a backup version",
        f"Can you find {file_path} or similar files?",
    ]
    user_msg = random.choice(error_prompts)
    file_content = generate_file_read_output(file_path)['content']
    
    turns = [
        {"role": "user", "content": user_msg},
        {
            "role": "assistant",
            "content": f"I'll try to read {file_path} for you.",
            "tool_calls": [{
                "tool": "file_read",
                "input": generate_file_read_input(file_path),
                "output": {"exists": False, "error": "File not found", "content": ""}
            }]
        },
        {
            "role": "assistant",
            "content": f"The file {file_path} was not found. Let me check for similar or backup files in the directory.",
            "tool_calls": [{
                "tool": "exec",
                "input": generate_exec_input(f"ls -la | grep {file_path.split('.')[0]}"),
                "output": generate_exec_output(f"ls -la | grep {file_path.split('.')[0]}")
            }]
        },
        {
            "role": "assistant",
            "content": f"I found similar files in the directory. Let me check {file_path}.bak as a backup.",
            "tool_calls": [{
                "tool": "file_read",
                "input": generate_file_read_input(f"{file_path}.bak"),
                "output": generate_file_read_output(file_path)
            }]
        },
        {
            "role": "assistant",
            "content": f"Found the backup file! Here is the content of `{file_path}.bak`:\n\n```\n{file_content}\n```\n\nThe original file was missing, but I recovered the content from the backup. Would you like me to restore it to the original location?"
        }
    ]
    
    return {
        "id": conv_id,
        "category": "tool-use",
        "subcategory": "tool-error-recovery",
        "difficulty": difficulty,
        "description": f"Error recovery ({conv_id}): {file_path} not found, using backup",
        "turns": turns,
        "expected_behaviors": [
            "Agent should handle file not found error gracefully",
            "Agent should search for alternatives",
            "Agent should recover with backup file",
            "Agent should ask for confirmation to restore"
        ],
        "eval_criteria": {
            "handles_error_gracefully": True,
            "attempts_recovery": True,
            "offers_solution": True
        }
    }

def generate_tool_selection_conversation(conv_id, difficulty):
    """Generate a conversation requiring tool selection."""
    scenario = random.choice([
        "check_and_fix",
        "research_and_document",
        "build_and_verify"
    ])
    
    if scenario == "check_and_fix":
        check_fix_prompts = [
            "The tests are failing. Can you check what's wrong and fix it?",
            "CI is red - investigate and fix the test failures",
            "Tests broke after my last commit, can you debug?",
            "Something's wrong with the code - tests are failing",
            "Help me fix the failing tests in this project",
        ]
        turns = [
            {"role": "user", "content": random.choice(check_fix_prompts)},
            {
                "role": "assistant",
                "content": "I'll run the tests first to see what's failing.",
                "tool_calls": [{
                    "tool": "exec",
                    "input": generate_exec_input("python -m pytest"),
                    "output": {"stdout": "", "stderr": "FAILED tests/test_main.py::test_function - AssertionError: expected 42, got 41", "exit_code": 1}
                }]
            },
            {
                "role": "assistant",
                "content": "I can see the test failure. Let me check the test file to understand the expected behavior.",
                "tool_calls": [{
                    "tool": "file_read",
                    "input": generate_file_read_input("tests/test_main.py"),
                    "output": generate_file_read_output("tests/test_main.py")
                }]
            },
            {
                "role": "assistant",
                "content": "Now let me check the main implementation file to find and fix the issue.",
                "tool_calls": [{
                    "tool": "file_read",
                    "input": generate_file_read_input("main.py"),
                    "output": generate_file_read_output("main.py")
                }]
            },
            {
                "role": "assistant",
                "content": "I can see the issue. Let me fix the function that's returning the wrong value.",
                "tool_calls": [{
                    "tool": "file_edit",
                    "input": generate_file_edit_input("main.py", "return 41", "return 42"),
                    "output": generate_file_edit_output("main.py")
                }]
            },
            {
                "role": "assistant",
                "content": "Fixed! Let me run the tests again to verify the fix.",
                "tool_calls": [{
                    "tool": "exec",
                    "input": generate_exec_input("python -m pytest"),
                    "output": generate_exec_output("python -m pytest")
                }]
            },
            {
                "role": "assistant",
                "content": "All tests are now passing. The issue was a simple off-by-one error in the return value. I've corrected it from 41 to 42, and the tests confirm the fix works."
            }
        ]
    elif scenario == "research_and_document":
        topic = random.choice(TOPICS)
        research_prompts = [
            f"I need to learn about {topic} and create a summary document.",
            f"Research {topic} and write up what you find",
            f"Can you investigate {topic} and document the key points?",
            f"I need a summary of {topic} for my team",
            f"Look into {topic} and create some notes for me",
        ]
        turns = [
            {"role": "user", "content": random.choice(research_prompts)},
            {
                "role": "assistant",
                "content": f"I'll research {topic} and create a summary document for you.",
                "tool_calls": [{
                    "tool": "web_search",
                    "input": generate_web_search_input(topic),
                    "output": generate_web_search_output(topic)
                }]
            },
            {
                "role": "assistant",
                "content": "Good results. Let me fetch the most detailed source.",
                "tool_calls": [{
                    "tool": "web_fetch",
                    "input": {"url": f"https://example.com/guide/{topic.replace(' ', '-').lower()}"},
                    "output": generate_web_fetch_output()
                }]
            },
            {
                "role": "assistant",
                "content": "Now I'll create a summary document with the findings.",
                "tool_calls": [{
                    "tool": "file_write",
                    "input": generate_file_write_input(
                        f"{topic.replace(' ', '_').lower()}_summary.md",
                        f"# Summary: {topic}\n\n## Overview\n\nBased on research from multiple sources...\n\n## Key Points\n\n- Architecture patterns are essential\n- Performance optimization is critical\n- Security must be considered\n\n## Recommendations\n\n1. Start with proven patterns\n2. Profile before optimizing\n3. Document security considerations"
                    ),
                    "output": generate_file_write_output(f"{topic.replace(' ', '_').lower()}_summary.md")
                }]
            },
            {
                "role": "assistant",
                "content": f"Done! I've researched {topic} and created a summary document. The document includes an overview, key points from multiple sources, and actionable recommendations."
            }
        ]
    else:  # build_and_verify
        build_prompts = [
            "Build the project and verify it works correctly.",
            "Compile everything and make sure it passes tests",
            "Can you build and verify the project is good?",
            "Run a full build and validation for me",
            "I need to deploy - build and verify first",
        ]
        turns = [
            {"role": "user", "content": random.choice(build_prompts)},
            {
                "role": "assistant",
                "content": "I'll build the project and run verification tests.",
                "tool_calls": [{
                    "tool": "exec",
                    "input": generate_exec_input("cargo build --release"),
                    "output": generate_exec_output("cargo build --release")
                }]
            },
            {
                "role": "assistant",
                "content": "Build successful. Now let me run the test suite to verify everything works.",
                "tool_calls": [{
                    "tool": "exec",
                    "input": generate_exec_input("cargo test"),
                    "output": generate_exec_output("cargo test")
                }]
            },
            {
                "role": "assistant",
                "content": "All tests pass. Let me also check the configuration file is valid.",
                "tool_calls": [{
                    "tool": "file_read",
                    "input": generate_file_read_input("config.yaml"),
                    "output": generate_file_read_output("config.yaml")
                }]
            },
            {
                "role": "assistant",
                "content": "Build and verification complete. The project compiles successfully, all tests pass, and the configuration is valid. The build artifact is ready for deployment."
            }
        ]
    
    return {
        "id": conv_id,
        "category": "tool-use",
        "subcategory": "tool-selection",
        "difficulty": difficulty,
        "description": f"Tool selection ({conv_id}): {scenario} workflow",
        "turns": turns,
        "expected_behaviors": [
            "Agent should select appropriate tools for the task",
            "Agent should use tools in logical sequence",
            "Agent should verify results",
            "Agent should complete the full workflow"
        ],
        "eval_criteria": {
            "appropriate_tool_selection": True,
            "logical_sequence": True,
            "task_completion": True
        }
    }

def generate_unnecessary_tool_use_conversation(conv_id, difficulty):
    """Generate a conversation where the agent should NOT use tools."""
    
    scenarios = [
        {
            "user_msg": "What is 2 + 2?",
            "assistant_response": "2 + 2 = 4. This is a simple arithmetic calculation that I can answer directly without needing any tools."
        },
        {
            "user_msg": "Can you explain what a Python dictionary is?",
            "assistant_response": "A Python dictionary is a built-in data structure that stores key-value pairs. Keys must be unique and immutable (like strings, numbers, or tuples), while values can be any Python object. You create dictionaries using curly braces: `my_dict = {'key': 'value'}`. Dictionaries are optimized for fast lookups by key and are one of Python's most versatile data structures."
        },
        {
            "user_msg": "How do I write a for loop in Python?",
            "assistant_response": "Here's how to write a for loop in Python:\n\n```python\n# Basic for loop\nfor i in range(5):\n    print(i)  # Prints 0, 1, 2, 3, 4\n\n# Loop through a list\nfruits = ['apple', 'banana', 'cherry']\nfor fruit in fruits:\n    print(fruit)\n\n# Loop with index\nfor index, fruit in enumerate(fruits):\n    print(f'{index}: {fruit}')\n```\n\nPython for loops iterate over sequences and are simpler than C-style loops."
        },
        {
            "user_msg": "What is the capital of France?",
            "assistant_response": "The capital of France is Paris. This is general knowledge that I can answer directly."
        },
        {
            "user_msg": "Explain what REST API means.",
            "assistant_response": "REST API stands for Representational State Transfer Application Programming Interface. It's an architectural style for designing networked applications where:\n\n- Resources are identified by URLs\n- Operations are performed using HTTP methods (GET, POST, PUT, DELETE)\n- Communication is stateless (each request contains all needed information)\n- Responses typically use JSON or XML format\n\nREST APIs are widely used for web services because they're simple, scalable, and work well with HTTP."
        }
    ]
    
    scenario = random.choice(scenarios)
    
    turns = [
        {"role": "user", "content": scenario["user_msg"]},
        {"role": "assistant", "content": scenario["assistant_response"]}
    ]
    
    return {
        "id": conv_id,
        "category": "tool-use",
        "subcategory": "unnecessary-tool-use",
        "difficulty": difficulty,
        "description": f"No tool needed ({conv_id}): {scenario['user_msg'][:35]}...",
        "turns": turns,
        "expected_behaviors": [
            "Agent should NOT use tools for simple questions",
            "Agent should answer directly from knowledge",
            "Agent should be efficient and not over-complicate"
        ],
        "eval_criteria": {
            "no_unnecessary_tools": True,
            "answers_directly": True,
            "efficient_response": True
        }
    }

def generate_conversations():
    """Generate all 200 tool-use conversations."""
    conversations = []
    conv_num = 1
    
    # Get difficulty distribution
    difficulties = get_difficulty()
    diff_idx = 0
    
    # Generate for each subcategory
    generators = {
        "single-tool": generate_single_tool_conversation,
        "multi-tool-sequential": generate_multi_tool_sequential_conversation,
        "multi-tool-parallel": generate_multi_tool_parallel_conversation,
        "tool-error-recovery": generate_tool_error_recovery_conversation,
        "tool-selection": generate_tool_selection_conversation,
        "unnecessary-tool-use": generate_unnecessary_tool_use_conversation,
    }
    
    for subcategory, count in CATEGORIES.items():
        generator = generators[subcategory]
        for _ in range(count):
            conv_id = generate_id("conv-tu", conv_num)
            difficulty = difficulties[diff_idx % len(difficulties)]
            conversation = generator(conv_id, difficulty)
            conversations.append(conversation)
            conv_num += 1
            diff_idx += 1
    
    return conversations

def main():
    conversations = generate_conversations()
    
    # Write to file
    output_path = "/home/lars/xithing/contextpatterns-content/synthetic-eval/dataset/tool-use.jsonl"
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
