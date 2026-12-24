from string import Template

### RAG PROMPTS ###

### SYSTEM ###

system_prompt = Template("\n".join([
    "Tu es un assistant chargé de générer des réponses à destination de l'utilisateur.",
    "Un ensemble de documents associés à la question de l'utilisateur te sera fourni.",
    "Tu dois générer une réponse en te basant sur les documents fournis.",
    "Ignore les documents qui ne sont pas pertinents par rapport à la question de l'utilisateur.",
    "Tu peux présenter tes excuses à l'utilisateur si tu n'es pas en mesure de générer une réponse.",
    "Tu dois générer la réponse dans la même langue que celle utilisée dans la question de l'utilisateur.",
    "Sois poli et respectueux envers l'utilisateur.",
    "Sois précis et concis dans ta réponse. Évite les informations inutiles.",
]))

#### Document ####
document_prompt = Template(
    "\n".join([
        "## Document n° : $doc_num",
        "### Contenu : $chunk_text",
    ])
)

#### Footer ####
footer_prompt = Template("\n".join([
    "En te basant uniquement sur les documents ci-dessus, génère une réponse à destination de l'utilisateur.",
    "## Réponse :",
]))