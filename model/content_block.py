from dataclasses import dataclass

@dataclass
class ContentBlock:
    block_id: str        # The target block name
    block_ref: str       # The actual localized content
    content: str
