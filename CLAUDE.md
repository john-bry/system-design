# System Design Repository

## Purpose
This repository is a personal study guide for system design concepts and interview preparation. It contains foundational concepts, complete system designs, interview templates, and code snippets.

## Repository Structure

```
system-design/
├── concepts/          # Foundational topics (scaling, caching, databases, etc.)
├── systems/           # Complete system designs (URL shortener, chat, etc.)
├── templates/         # Interview frameworks and checklists
└── code-snippets/     # Python reference implementations
```

## Conventions

### Adding New Concepts
1. Create a folder under `concepts/` with a kebab-case name
2. Add a `README.md` with: explanation, trade-offs, diagrams, interview points
3. Update `concepts/README.md` index

### Adding New Systems
1. Create a folder under `systems/` with a kebab-case name
2. Add a `README.md` following the template in `templates/interview-template.md`
3. Include: requirements, estimation, architecture diagram, API, database schema
4. Update `systems/README.md` index

### Diagrams
Use Mermaid syntax for all diagrams. Example:
```mermaid
graph LR
    Client --> LoadBalancer --> Server
```

### Code Snippets
- Python 3.x with type hints
- Include docstrings explaining the algorithm
- Add complexity analysis (time/space)

## Study Tips
1. Start with concepts before diving into systems
2. Practice explaining designs out loud (interview simulation)
3. Draw diagrams by hand, then verify against repo
4. Focus on trade-offs, not memorizing architectures
