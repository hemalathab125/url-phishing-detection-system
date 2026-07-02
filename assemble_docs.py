import os

# Order of sections as requested and planned
sections = [
    "abstract.md",
    "introduction.md",
    "literature_survey.md",
    "modules.md",
    "system_requirement.md",
    "functional_requirements.md",
    "nonfunctional_requirements.md",
    "system_design.md",
    "system_implementation.md",
    "coding.md",
    "output.md",
    "future_enhancement.md",
    "conclusion.md",
    "references.md"
]

docs_dir = "docs"
output_file = "project_documentation_full.md"

def assemble_docs():
    print(f"Assembling documentation from {docs_dir}/...")
    full_content = ""
    
    for filename in sections:
        filepath = os.path.join(docs_dir, filename)
        if os.path.exists(filepath):
            print(f"Adding {filename}...")
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                full_content += content + "\n\n---\n\n" # Add page separator
        else:
            print(f"Warning: {filename} not found!")
            
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(full_content)
        
    print(f"Successfully created {output_file}")
    
    # Word count check
    words = len(full_content.split())
    print(f"Total word count: {words}")
    pages = words / 300 # Rough estimate of 300 words per page
    print(f"Estimated pages: {pages:.1f}")

if __name__ == "__main__":
    assemble_docs()
