# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

The Clinical Trial Protocol AI Designer is a sophisticated multi-agent AI system that orchestrates 12 specialized AI agents to collaboratively design clinical trial protocols through structured debates. Built with CrewAI and Streamlit, it aims to reduce protocol amendments by 73% and achieve $2.4M average cost savings per trial.

## Development Commands

### Python Backend
- **Install dependencies**: `uv sync` (uses uv.lock)
- **Run main application**: `streamlit run main_enhanced.py`
- **Run tests**: `python tests/run_all_tests.py`
- **Individual test modules**:
  - Validation: `python tests/test_validation_engine.py`
  - Generator: `python tests/test_protocol_generator.py`
  - PDF: `python tests/test_pdf_generation.py`

### Next.js Frontend (nextjs-ui/)
- **Install dependencies**: `cd nextjs-ui && npm install`
- **Development server**: `cd nextjs-ui && npm run dev`
- **Build**: `cd nextjs-ui && npm run build`
- **Production**: `cd nextjs-ui && npm start`
- **Lint**: `cd nextjs-ui && npm run lint`

### Common Entry Points
- `main_enhanced.py`: Primary Streamlit application with progressive wizard
- `main_generator.py`: Basic protocol generator
- `main_simple.py`: Simplified interface
- `test_app.py`: Test application runner

## Architecture Overview

### Multi-Agent System
The core system uses a 4-tier agent hierarchy (src/agents/):
- **Tier 1 (40% value)**: Medical Monitor, Statistician, Regulatory Affairs
- **Tier 2 (35% value)**: Site Feasibility, Patient Burden, Budget & Timeline  
- **Tier 3 (17% value)**: Data Management, Technology Innovation, Supply Chain
- **Tier 4 (8% value)**: Ethics & Diversity, Risk Management, Competitive Intelligence

All agents are configured in `src/agents/agent_configs.py` with detailed backstories and tools.

### Data Models (src/models/)
- `protocol.py`: Core protocol data structures using Pydantic
- `enhanced_protocol.py`: Extended protocol with comprehensive validation
- `nih_protocol.py`: NIH-compliant protocol templates
- `debate.py`: Structured agent debate models

### Key Components
- **Protocol Generation**: `src/agents/comprehensive_generator.py` creates 60-80 page protocols
- **Validation Engine**: `src/validation/protocol_validator.py` performs safety and regulatory compliance checks
- **PDF Export**: `src/export/pdf_generator.py` generates professional pharmaceutical-grade PDFs
- **Database**: SQLite-based protocol storage with seeding from attached PDFs
- **UI Components**: Progressive wizard interface in `src/ui/`

### Safety-Critical Features
- FDA safety validation blocks inappropriate interventions (e.g., fentanyl for cancer)
- Comprehensive regulatory compliance checking
- Amendment prevention through upfront expert review
- Professional-grade protocol structure matching pharmaceutical standards

### External Dependencies
- **Groq API**: Primary LLM (LLaMA 3.3 70B) for agent reasoning
- **CrewAI 0.28.8+**: Multi-agent orchestration framework
- **Streamlit**: Web UI framework
- **SerperDev API**: Web search for agent research

## Development Patterns

### Adding New Agents
1. Define agent config in `src/agents/agent_configs.py`
2. Assign appropriate tier (1-4) and value contribution
3. Implement specialized tools if needed
4. Update agent factory in `src/agents/agent_factory.py`

### Protocol Model Extensions
- All models inherit from Pydantic BaseModel
- Use appropriate validation and Field constraints
- Follow NIH Protocol Template structure for regulatory compliance
- Include comprehensive docstrings for complex medical concepts

### UI Development
- Streamlit components in `src/ui/` follow progressive disclosure pattern
- Validation results display through `validation_dashboard.py`
- Export functionality integrated with PDF generation
- Demo examples pre-load realistic clinical trial data

### Testing Strategy
- Component health checks verify imports and initialization
- Functional tests validate protocol generation and validation
- PDF generation tests ensure professional output quality
- Use `tests/run_all_tests.py` for comprehensive system validation

## Critical Considerations

### Medical Safety
- All protocol generation includes mandatory safety validation
- Inappropriate interventions are blocked with detailed warnings
- Safety-critical rejections override consensus scoring
- Medical appropriateness checks against FDA rules

### Regulatory Compliance
- Protocols must follow NIH Protocol Template (15 sections)
- Industry-standard formatting for regulatory submission
- Evidence-based recommendations using historical data
- Professional-grade documentation matching pharmaceutical protocols

### Performance
- Large language model calls can be expensive - optimize prompts
- PDF generation for comprehensive protocols takes 10-30 seconds
- Database queries optimized for protocol similarity searches
- Streamlit session state management for wizard progression

### Data Handling
- Protocol database (`protocol_database.db`) contains real clinical data
- Attachment files in `attached_assets/` provide protocol examples
- Export functions generate professional documentation
- Historical protocol data used for evidence-based recommendations