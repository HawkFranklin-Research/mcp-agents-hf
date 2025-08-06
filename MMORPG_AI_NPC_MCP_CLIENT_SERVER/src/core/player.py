"""
Player Domain Model

This module contains the Player dataclass representing a player entity
in the MMORPG game world.
"""

import time
from dataclasses import dataclass


@dataclass
class Player:
    """
    Player entity representing both human players and AI agents.
    
    Contains all player state including position, stats, and session info.
    """
    id: str
    name: str
    type: str  # "human" or "ai_agent"
    x: int = 100
    y: int = 100
    level: int = 1
    hp: int = 100
    max_hp: int = 100
    gold: int = 50
    experience: int = 0
    last_active: float = 0
    session_hash: str = ""
    ai_agent_id: str = ""  # For AI agents connected via MCP

    def __post_init__(self):
        """Initialize last_active timestamp if not set."""
        if self.last_active == 0:
            self.last_active = time.time()

    def is_active(self, timeout_seconds: int = 300) -> bool:
        """Check if player is considered active (within timeout)."""
        return (time.time() - self.last_active) < timeout_seconds

    def update_activity(self):
        """Update the last_active timestamp to current time."""
        self.last_active = time.time()

    def can_level_up(self) -> bool:
        """Check if player has enough experience to level up."""
        return self.experience >= self.level * 100

    def level_up(self):
        """Level up the player, increasing stats."""
        if self.can_level_up():
            self.level += 1
            self.max_hp += 10
            self.hp = self.max_hp
            self.gold += 10
            return True
        return False

    def is_alive(self) -> bool:
        """Check if player is alive (hp > 0)."""
        return self.hp > 0

    def heal(self, amount: int):
        """Heal the player by the specified amount."""
        self.hp = min(self.max_hp, self.hp + amount)

    def take_damage(self, amount: int):
        """Apply damage to the player."""
        self.hp = max(0, self.hp - amount)

    def move_to(self, x: int, y: int):
        """Move player to specific coordinates."""
        self.x = x
        self.y = y
        self.update_activity()

    def get_stats(self) -> dict:
        """Get player statistics as a dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "level": self.level,
            "hp": f"{self.hp}/{self.max_hp}",
            "gold": self.gold,
            "experience": self.experience,
            "x": self.x,
            "y": self.y,
            "position": f"({self.x}, {self.y})",
            "active": self.is_active()
        }
