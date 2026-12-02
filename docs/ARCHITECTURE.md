# AI pipeline
User question -> language detection -> POP entity/alias extraction -> intent classification -> safety routing -> Neo4j retrieval -> evidence retrieval -> multi-turn context -> optional LLM -> answer-length guard -> final answer with evidence.

The terminal response `没有识别到足够的POP类型` is deliberately not used.

Non-medical questions do not go through the POP medical template.

Repeated questions may have different wording while preserving the same medical evidence and safety boundaries.
