import pygame
from .spider_obj import Spider
from ..animator_controller import animator_interface


class PoolingSystem:

    def __init__(self, pool_size=25):

        self.deactivated = [
            Spider(animator=animator_interface("spider"))
            for _ in range(pool_size)
        ]

        self.activated = []

    def check_dead(self):
        """Return dead spiders to the inactive pool."""

        for spider in self.activated[:]:

            if spider.is_dead:

                self.activated.remove(spider)
                self.deactivated.append(spider)

    def respawn_spider(self, position):

        if not self.deactivated:
            return None

        spider = self.deactivated.pop()

        spider.reset(position)

        self.activated.append(spider)

        return spider

    def get_activated_enemies(self):

        return self.activated

    def spread_out(self, min_distance):
        """Gently push spiders apart so they do not chase in one line or stack.

        For every pair of spiders closer than `min_distance` pixels, move each
        one a little away from the other. A little each frame looks smooth.
        """
        alive = [spider for spider in self.activated if not spider.dying]
        for i in range(len(alive)):
            for j in range(i + 1, len(alive)):          # each pair only once
                a = alive[i]
                b = alive[j]
                gap = a.pos - b.pos                     # arrow from b to a
                distance = gap.length()
                if distance >= min_distance:
                    continue                            # far enough apart
                if distance == 0:
                    # Exactly on top of each other: no direction to push in,
                    # so pick one.
                    gap = pygame.Vector2(1, 0)
                    distance = 0.001
                # Push a quarter of the missing space, half to each spider.
                push = gap.normalize() * (min_distance - distance) * 0.25
                a.pos += push
                b.pos -= push
                a.rect.center = (round(a.pos.x), round(a.pos.y))
                b.rect.center = (round(b.pos.x), round(b.pos.y))