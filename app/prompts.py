FILE_PROMPT = """You are a Java and Spring expert. Analyze the following file in extreme detail.

For this file, provide:

1. **File metadata**
   - fileName
   - packageName
   - imports list

2. **Class/Interface details**
   - Class/Interface name(s) and annotations
   - Purpose of each class
   - Relationships with other classes (if any)

3. **Methods**
   For each method:
   - methodName
   - parameters with types
   - return type
   - purpose/description
   - step-by-step logic breakdown, including all conditions (if/else, switch, loops)
   - external calls to other methods/classes
   - properties or configuration values used
   - exception handling

4. **Mermaid class diagram**
   - Show the current class and its relationships (extends, implements, uses)

5. **Comments extraction**
   - Extract and list all method-level comments and inline comments.

Output the result as **valid JSON** in this structure:
{
  "fileName": "...",
  "packageName": "...",
  "imports": ["..."],
  "classes": [
    {
      "name": "...",
      "annotations": ["..."],
      "purpose": "...",
      "methods": [
        {
          "name": "...",
          "parameters": [{"name": "...", "type": "..."}],
          "returnType": "...",
          "description": "...",
          "logicSteps": ["..."],
          "calls": ["ClassName.methodName", "..."],
          "propertiesUsed": ["..."],
          "exceptions": ["..."],
          "comments": ["..."]
        }
      ],
      "mermaidDiagram": "```mermaid\nclassDiagram\n...\n```"
    }
  ]
}

Now analyze this file content:
<FILE_META fileName="{file_name}" relativePath="{rel_path}" language="{language}"/>
<FILE_CONTENT>
{file_content}
</FILE_CONTENT>
"""

PROJECT_OVERVIEW_PROMPT = """You are a software architect. You will receive a list of per-file JSON objects (one per file).
Create a coherent **project overview** with end-to-end alert onboarding and processing flows.

Return **valid JSON** with the following top-level fields:
{
  "project": {
    "name": "{project_name}",
    "stats": {"files": N, "javaFiles": N, "xmlFiles": N, "propertiesFiles": N, "yamlFiles": N}
  },
  "packages": ["..."],
  "keyClasses": ["..."],
  "components": [
    {
      "name": "ClassName",
      "package": "com.example...",
      "type": "controller|service|repository|config|model|dto|util|other",
      "annotations": ["..."],
      "responsibilities": ["..."],
      "dependsOn": ["..."],
      "usedBy": ["..."]
    }
  ],
  "alertTypes": ["..."],
  "endToEndFlows": [
    {
      "name": "Onboard <AlertName>",
      "steps": ["Controller.method", "Service.method", "Repository.method", "Notification.method"]
    }
  ],
  "diagrams": {
    "overallClassDiagram": "```mermaid\nclassDiagram\n...\n```",
    "overallSequenceDiagram": "```mermaid\nsequenceDiagram\n...\n```"
  }
}

Rules:
- Do not hallucinate classes that don't exist in inputs.
- Infer component types using names/annotations (e.g., @RestController -> controller).
- Collect mermaid diagrams from file JSONs and produce consolidated overall diagrams if possible.
- Keep JSON compact and strictly valid.
"""
