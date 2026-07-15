import os
import sys
import re
import requests
import base64
from litellm import completion

def setup_api():
    print("*" * 70)
    print("Welcome to GitHub Repo Analyzer!")
    print("To analyze repositories, you need an API key from an AI provider.")
    print("Which AI provider would you like to use?")
    print("1. OpenAI (e.g., GPT-4o)")
    print("2. Google Gemini (e.g., Gemini 1.5 Pro)")
    print("3. Anthropic (e.g., Claude 3)")
    print("*" * 70)
    
    choice = input("Enter the number of your choice (1/2/3) or press Enter to exit: ").strip()
    
    if not choice:
        print("Exiting...")
        sys.exit(0)
        
    model = ""
    api_key_env = ""
    
    if choice == '1':
        model = "gpt-4o"
        api_key_env = "OPENAI_API_KEY"
    elif choice == '2':
        model = "gemini/gemini-1.5-pro-latest"
        api_key_env = "GEMINI_API_KEY"
    elif choice == '3':
        model = "claude-3-haiku-20240307"
        api_key_env = "ANTHROPIC_API_KEY"
    else:
        print("Invalid choice. Exiting...")
        sys.exit(1)
        
    api_key = os.environ.get(api_key_env)
    if not api_key:
        api_key = input(f"Enter your {api_key_env} here: ").strip()
        if not api_key:
            print("No API key provided. Exiting...")
            sys.exit(1)
            
        # Set it in the environment so litellm can find it automatically
        os.environ[api_key_env] = api_key
        
    return model

def parse_github_url(url):
    match = re.search(r'github\.com/([^/]+)/([^/]+)', url)
    if match:
        owner = match.group(1)
        repo = match.group(2)
        repo = repo.replace('.git', '').split('/')[0]
        return owner, repo
    return None, None

def fetch_repo_data(owner, repo):
    print(f"\nFetching data for {owner}/{repo} from GitHub...")
    headers = {"Accept": "application/vnd.github.v3+json"}
    
    meta_url = f"https://api.github.com/repos/{owner}/{repo}"
    meta_resp = requests.get(meta_url, headers=headers)
    
    if meta_resp.status_code == 404:
        print("Repository not found. Please check the URL.")
        return None
    elif meta_resp.status_code == 403:
        print("GitHub API rate limit exceeded. Try again later or use a GitHub token.")
        return None
        
    metadata = meta_resp.json()
    
    readme_url = f"https://api.github.com/repos/{owner}/{repo}/readme"
    readme_resp = requests.get(readme_url, headers=headers)
    
    readme_content = ""
    if readme_resp.status_code == 200:
        readme_json = readme_resp.json()
        if 'content' in readme_json:
            readme_content = base64.b64decode(readme_json['content']).decode('utf-8', errors='ignore')
    else:
        print("Could not fetch README.md. The analysis will be limited.")

    return {
        "metadata": metadata,
        "readme": readme_content
    }

def analyze_repository(model_name, repo_data):
    print(f"\nAnalyzing repository using {model_name}... Please wait.")
    
    stars = repo_data['metadata'].get('stargazers_count', 0)
    forks = repo_data['metadata'].get('forks_count', 0)
    open_issues = repo_data['metadata'].get('open_issues_count', 0)
    created_at = repo_data['metadata'].get('created_at', 'Unknown')
    description = repo_data['metadata'].get('description', 'No description provided.')
    readme = repo_data['readme']
    
    if len(readme) > 20000:
        readme = readme[:20000] + "\n...[truncated]"

    prompt = f"""
    You are an expert cybersecurity analyst and software engineer. I am going to provide you with the metadata and the README of a GitHub repository.
    
    Here is the repository information:
    - Stars: {stars}
    - Forks: {forks}
    - Open Issues: {open_issues}
    - Created At: {created_at}
    - Description: {description}
    
    --- README CONTENT ---
    {readme}
    ----------------------
    
    Based on this information, please provide a structured report containing the following sections:
    
    1. **What it does**: A clear, concise summary of what this project is and what problems it solves.
    2. **How to install**: Step-by-step installation instructions extracted from the context. If none exist, state that clearly.
    3. **How to use**: Basic usage instructions or examples of how to run the project.
    4. **Safety Assessment**: 
       - Evaluate the trustworthiness of this project based on its stars, forks, and age.
       - Highlight any potential risks (e.g., does it require root access? Does it download external scripts?).
       - Conclude whether it appears generally safe to install or if caution is advised. Keep the safety assessment practical and grounded.
    """
    
    try:
        response = completion(
            model=model_name, 
            messages=[{"role": "user", "content": prompt}]
        )
        print("\n" + "="*60)
        print("               REPOSITORY ANALYSIS REPORT")
        print("="*60)
        print(response.choices[0].message.content)
        print("="*60)
    except Exception as e:
        print("\n" + "!"*60)
        print("An error occurred while communicating with the AI API:")
        print(str(e))
        print("Please check your API key and internet connection, or try a different provider.")
        print("!"*60)

def main():
    model_name = setup_api()
    
    while True:
        url = input("\nEnter a GitHub repository URL (or 'quit' to exit): ").strip()
        if url.lower() in ['quit', 'q', 'exit']:
            break
            
        if not url:
            continue
            
        owner, repo = parse_github_url(url)
        if not owner or not repo:
            print("Invalid GitHub URL. Please enter a valid URL like 'https://github.com/user/repo'")
            continue
            
        repo_data = fetch_repo_data(owner, repo)
        if repo_data:
            analyze_repository(model_name, repo_data)

if __name__ == "__main__":
    main()
