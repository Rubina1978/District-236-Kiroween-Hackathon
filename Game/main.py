import pygame
import os
from GameScripts.world_builder import world_build
from GameScripts.animator_controller import animator_interface
from GameScripts.Player.player_obj import Player
from GameScripts.Sprites.y_sort import YSortCameraGroup
from GameScripts.weapons.shooting import Shooting
from GameScripts.UI.display_rewards import RewardPopup
from GameScripts.UI.damage_flash import DamageFlash
from GameScripts.game_state import GameState, GameStateManager
from GameScripts.UI.main_menu import MainMenu
from GameScripts.EndGame.bottle_reveal import BottleReveal
from GameScripts.UI.screens import (
    make_help_screen, make_credits_screen,
    make_game_over_screen, make_victory_screen, make_pause_screen
)
from GameScripts.score import Score, load_best_score, save_best_score
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BG_COLOR, GAME_TITLE, RUNNING_ON_WEB, START_X, START_Y, SPIDER_SPREAD_DISTANCE
import random
import asyncio

async def main():
    pygame.mixer.pre_init(
        frequency=44100,
        size=-16,
        channels=2,
        buffer=4096
    )
    pygame.init()

    music_muted = False
    # Milliseconds between attempts to start the next music track (see the loop).
    MUSIC_RETRY_MS = 3000
    last_music_try_ms = 0
    whiskey_found = False
    best_score = load_best_score()
    score = Score()
    perma_multiplier = 0

    # Load background music
    MusicTracks = [
        "Assets/Audio/Background/Retro Ant Soldiers.ogg",
        "Assets/Audio/Background/Spiders.ogg",
        "Assets/Audio/Background/Star Gazer.ogg"
    ]
    CurrentTrack = random.choice(MusicTracks)

    pygame.mixer.music.load(CurrentTrack)
    # On the website, one track loops forever (-1), so no music file is ever
    # loaded again while playing. On the computer, tracks change (see the loop).
    pygame.mixer.music.play(-1 if RUNNING_ON_WEB else 0)

    # Walk sound effects
    walk1 = pygame.mixer.Sound("Assets/Audio/SoundFX/Run/Fantozzi-StoneL1.ogg")
    walk2 = pygame.mixer.Sound("Assets/Audio/SoundFX/Run/Fantozzi-StoneL2.ogg")
    walk3 = pygame.mixer.Sound("Assets/Audio/SoundFX/Run/Fantozzi-StoneL3.ogg")
    walk4 = pygame.mixer.Sound("Assets/Audio/SoundFX/Run/Fantozzi-StoneR1.ogg")
    walk5 = pygame.mixer.Sound("Assets/Audio/SoundFX/Run/Fantozzi-StoneR2.ogg")
    walk6 = pygame.mixer.Sound("Assets/Audio/SoundFX/Run/Fantozzi-StoneR3.ogg")

    walk1.set_volume(0.08)
    walk2.set_volume(0.08)
    walk3.set_volume(0.08)
    walk4.set_volume(0.08)
    walk5.set_volume(0.08)
    walk6.set_volume(0.08)

    walk_channel = pygame.mixer.Channel(1)

    # shooting sound effects
    shot1 = pygame.mixer.Sound("Assets/Audio/SoundFX/Shoot/shots/shotgun.ogg")
    shot2 = pygame.mixer.Sound("Assets/Audio/SoundFX/Shoot/shots/rifle.ogg")
    shot1.set_volume(0.25)
    shot2.set_volume(0.25)

    shoot_channel = pygame.mixer.Channel(2)

    shoot_sounds = [shot1, shot2]

    squash = pygame.mixer.Sound("Assets/Audio/SoundFX/Combat/squash.ogg")
    squash.set_volume(0.8)
    walking_sounds = [walk1, walk2, walk3, walk4, walk5, walk6]

    cardboard_box = pygame.mixer.Sound("Assets/Audio/SoundFX/Box/cardboard_box.ogg")
    cardboard_box.set_volume(0.55)
    ouch = pygame.mixer.Sound("Assets/Audio/SoundFX/Combat/ouch.ogg")

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    running = True
    pygame.display.set_caption(GAME_TITLE)

    # Start the player in the middle of the screen.
    # The ant starts in the middle of the map (see START_X / START_Y in settings.py).
    player_pos = pygame.Vector2(START_X, START_Y)

    # Load Player & set position.
    # Player loads all of its animation frames once when it is created.
    player = Player(animator=animator_interface(type="player"), pos=player_pos)

    # Load UI icons
    heart_icon = pygame.image.load(
        "Assets/Artwork/Icons/Heart.png"
    ).convert_alpha()

    ammo_icon = pygame.image.load(
        "Assets/Artwork/Icons/ShotgunShells.png"
    ).convert_alpha()

    box_icon = pygame.image.load(
        "Assets/Artwork/Environment/Objects/Box/box_1.png"
    )
    music_icon = pygame.image.load(
        "Assets/Artwork/Menu/sprite_vinyl0.png"
    )

    # Resize icons (optional)
    heart_icon = pygame.transform.scale(heart_icon, (32, 32))
    ammo_icon = pygame.transform.scale(ammo_icon, (32, 32))
    box_icon = pygame.transform.scale(box_icon, (32, 32))
    music_icon = pygame.transform.scale(music_icon, (64, 64))

    # Font for UI counters
    ui_font = pygame.font.Font(None, 32)

    # Holds every bullet that is currently flying.
    shooting = Shooting()

    # Reward popup — shown in the top-right corner when the player loots a box.
    reward_popup = RewardPopup()

    # Red flash over the screen when the ant is bitten.
    damage_flash = DamageFlash()

    # Build the world (a grid of environment objects).
    current_map = world_build(False)
    tile_map = world_build(True)
    boundaries = []
    boxes = []

    # Camera group with y-sorting: the player and the environment are drawn together
    # in one pass, sorted by Y position so lower sprites appear in front of higher ones.
    camera_group = YSortCameraGroup(screen)
    camera_group.add(player)

    alcohol_bottle = None
    has_bottle_spawned = False
    for sprite in current_map.get_sprites():
        if sprite.type != "alcohol":
            camera_group.add(sprite)
        else:
            alcohol_bottle = sprite

    camera_group.add_ground_grid(tile_map.grid)

    for row in tile_map.grid:
        for obj in row:

            if obj != 0 and obj.get_boundary():
                boundaries.append(obj)

    for row in current_map.grid:
        for obj in row:
            if obj != 0 and obj.get_type() == "box":
                boxes.append(obj)

    start_time = None
    time_left = 180  # 3 minutes in seconds

    # In Game UI ------------------------------------------------------
    def draw_ui(screen, player):

        # Health icon
        screen.blit(heart_icon, (20, 20))

        # Health counter
        health_text = ui_font.render(
            f"{player.lifeline.lives}/{player.lifeline.max_lives}",
            True,
            (255, 255, 255)
        )

        screen.blit(health_text, (60, 24))

        # Ammo icon
        screen.blit(ammo_icon, (20, 65))

        # Ammo counter
        ammo_text = ui_font.render(
            str(player.ammo),
            True,
            (255, 255, 255)
        )

        screen.blit(ammo_text, (60, 69))

        if start_time is not None:

            extraction_text = ui_font.render(
                f"SURVIVE: {timer_display}",
                True,
                (255, 255, 255)
            )

            screen.blit(extraction_text, (20, 160))
        
        if player.multiplier == 1:
            multiplier_text = ui_font.render(
                f"",
                True,
                (211, 211, 211)
            )
            screen.blit(multiplier_text, (750, 680))
        elif player.multiplier == 2:
            multiplier_text = ui_font.render(
                f"x{player.multiplier}",
                True,
                (255, 255, 255)
            )
            screen.blit(multiplier_text, (750, 680))
        elif player.multiplier == 4:
            multiplier_text = ui_font.render(
                f"x{player.multiplier}",
                True,
                (60, 170, 215)
            )
            screen.blit(multiplier_text, (750, 680))
        elif player.multiplier == 8:
            multiplier_text = ui_font.render(
                f"x{player.multiplier}",
                True,
                (255, 215, 0)
            )
            screen.blit(multiplier_text, (750, 680))
            
        
        # For displaying the player score for the session
        score_text = ui_font.render(
            f"Score: {score.return_points()}",
            True,
            (255, 255, 255)
        )

        screen.blit(score_text, (950, 680))

        best_score_text = ui_font.render(
            f"Best: {best_score}",
            True,
            (255, 255, 255)
        )

        screen.blit(best_score_text, (950, 620))

        screen.blit(music_icon, (20, 600))
        music_text = ui_font.render(
            f"{song}",
            True,
            (255, 255, 255)
        )
        # Only show a message while muted. Nothing is shown when sound is on.
        if music_muted:
            mute_text = ui_font.render("Muted", True, (255, 255, 255))
            screen.blit(mute_text, (20, 540))
        screen.blit(music_text, (105, 625))
    
    def start_new_game():
        """Build a brand new game and return everything the loop needs.

        Called when Play (or Try Again) is chosen, so every run starts fresh:
        full lives, full ammo, a new map and no spiders. The code inside is the
        same set-up that used to run once at the top of this file.
        """

        whiskey_found = False
        # Load Player & set position.
        # Player loads all of its animation frames once when it is created.
        player = Player(animator=animator_interface(type="player"), pos=player_pos)

        # Holds every bullet that is currently flying.
        shooting = Shooting()

        # Reward popup — shown in the top-right corner when the player loots a box.
        reward_popup = RewardPopup()

        # Red flash over the screen when the ant is bitten.
        damage_flash = DamageFlash()

        # Build the world (a grid of environment objects).
        current_map = world_build(False)
        tile_map = world_build(True)
        boundaries = []
        boxes = []

        # Camera group with y-sorting: the player and the environment are drawn together
        # in one pass, sorted by Y position so lower sprites appear in front of higher ones.
        camera_group = YSortCameraGroup(screen)
        camera_group.add(player)

        for sprite in current_map.get_sprites():
            camera_group.add(sprite)

        # Ground: only the tiles near the edge (the coloured fade) are drawn.
        # Everywhere else the repeating floor pattern already shows the same
        # grass, and drawing all ~37,000 tiles every frame would slow the game
        # down (especially on the website).
        edge_tiles_only = [
            [tile if tile != 0 and tile.is_edge_area else 0 for tile in row]
            for row in tile_map.grid
        ]
        camera_group.add_ground_grid(edge_tiles_only)

        for row in tile_map.grid:
            for obj in row:

                if obj != 0 and obj.get_boundary():
                    boundaries.append(obj)

        for row in current_map.grid:
            for obj in row:
                if obj != 0 and obj.get_type() == "box":
                    is_chest = obj.artwork != obj.type
                    touches_wall = False
                    for wall in boundaries:
                        if obj.rect.colliderect(wall.rect):
                            touches_wall = True
                    if touches_wall and not is_chest:
                        obj.kill()
                    else:
                        boxes.append(obj)
        
        player.score = 0

        return player, shooting, reward_popup, damage_flash, camera_group, boundaries, boxes, whiskey_found

    def leave_to_website():
        """if game is played on the website and player click quick game in game menu, the screen goes back to the game website"""
        import js
 
        js.eval("window.close(); setTimeout(function () { window.location.href = '../../'; }, 300);")

    def draw_loading(screen):
        """Show a message while the world is built (it takes a moment)."""
        screen.fill(BG_COLOR)
        message = ui_font.render("Loading...", True, (255, 255, 255))
        screen.blit(message, message.get_rect(center=screen.get_rect().center))
        pygame.display.flip()
    
    # End of In Game UI -------------------------------------------------------------------------
    # Which screen is showing. The game starts on the main menu.
    state_manager = GameStateManager()
    main_menu = MainMenu()
    help_screen = make_help_screen()
    credits_screen = make_credits_screen()
    game_over_screen = make_game_over_screen()
    victory_screen = make_victory_screen()
    pause_screen = make_pause_screen()
    menu_screens = {
        GameState.MAIN_MENU: main_menu,
        GameState.HELP: help_screen,
        GameState.CREDITS: credits_screen,
        GameState.GAME_OVER: game_over_screen,
        GameState.VICTORY: victory_screen,
        GameState.PAUSED: pause_screen,
    }

    music_rect = music_icon.get_rect(topleft=(20, 600))

    # The ending: the chest opens and the bottle floats up (see bottle_reveal.py).
    bottle_reveal = BottleReveal()
    # -------------------------------------------------------------------------------------------
    # Main game engine loop
    # -------------------------------------------------------------------------------------------
    while running:
        # dt is delta time in seconds. Movement uses this so speed does not depend
        # on the frame rate.
        dt = clock.tick(FPS) / 1500

        await asyncio.sleep(1 / (FPS * 2))

        # When a track ends, start another. Try at most once every few seconds:
        # in a web browser music cannot start until the player clicks, so
        # without this wait the game would reload a music file on every frame
        # and freeze.
        now_ms = pygame.time.get_ticks()
        if (not RUNNING_ON_WEB
                and not music_muted and not pygame.mixer.music.get_busy()
                and now_ms - last_music_try_ms > MUSIC_RETRY_MS):
            last_music_try_ms = now_ms
            CurrentTrack = random.choice(MusicTracks)
            pygame.mixer.music.load(CurrentTrack)
            pygame.mixer.music.play()
        
        if state_manager.current != GameState.PLAYING:
            action = None
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                    # M = mute / unmute, also on the menus.
                    music_muted = not music_muted
                    if music_muted:
                        pygame.mixer.music.pause()
                        pygame.mixer.stop()
                    else:
                        pygame.mixer.music.unpause()
                else:
                    action = menu_screens[state_manager.current].handle_event(event) or action

            if action == "play":
                # A new game each time: build it, then start.
                draw_loading(screen)
                (player, shooting, reward_popup, damage_flash,
                camera_group, boundaries, boxes, whiskey_found) = start_new_game()
                score.reset_points()
                clock.tick()  # ignore the time spent building, so the first dt is small
                bottle_reveal.reset()
                state_manager.change_to(GameState.PLAYING)
                continue
            elif action == "help":
                state_manager.change_to(GameState.HELP)
            elif action == "resume":
                clock.tick()
                state_manager.change_to(GameState.PLAYING)
                # Back to the game straight away: skip the menu drawing below,
                # because PLAYING is not a menu screen.
                continue
            elif action == "credits":
                state_manager.change_to(GameState.CREDITS)
            elif action == "menu":
                # Coming back after a game: the ant and spider turn to each other again.
                if state_manager.current in (GameState.GAME_OVER, GameState.VICTORY, GameState.PAUSED,):
                    main_menu.replay_characters()
                state_manager.change_to(GameState.MAIN_MENU)
                
            elif action == "quit":
                if RUNNING_ON_WEB:
                    leave_to_website()
                else:
                    running = False

            menu_screens[state_manager.current].update(dt)
            menu_screens[state_manager.current].draw(screen)
            pygame.display.flip()
            continue

        if whiskey_found == True:
            victory_screen.set_backdrop(screen)
            state_manager.change_to(GameState.VICTORY)
            if score.return_points() > best_score:
                best_score = score.return_points()
                save_best_score(best_score)
            score.reset_points()

        if player.lifeline.is_dead():
            if score.return_points() > best_score:
                best_score = score.return_points()
                save_best_score(best_score)
            score.reset_points()
            game_over_screen.set_backdrop(screen)
            state_manager.change_to(GameState.GAME_OVER)
        
        multiplier = player.multiplier

        # poll for events
        # pygame.QUIT event means the user clicked X to close your window
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                # M = mute / unmute (same as clicking the music icon).
                music_muted = not music_muted
                if music_muted:
                    pygame.mixer.music.pause()
                    pygame.mixer.stop()
                else:
                    pygame.mixer.music.unpause()
            elif (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
                    and not bottle_reveal.active):
                walk_channel.stop()
                pause_screen.set_backdrop(screen)
                state_manager.change_to(GameState.PAUSED)
                
                

            # MOUSEBUTTONDOWN fires once per click. button 1 is the left button.
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Check if the music icon was clicked
                if music_rect.collidepoint(event.pos):
                    music_muted = not music_muted

                    if music_muted:
                        pygame.mixer.music.pause()
                        pygame.mixer.stop()  # also cut sound effects that are playing
                    else:
                        pygame.mixer.music.unpause()
                else:
                    if not shoot_channel.get_busy():
                        if player.ammo > 0:
                            if not shoot_channel.get_busy():
                                shot = random.choice(shoot_sounds)
                                if not music_muted:
                                    shoot_channel.play(shot)
                            # where the cursor is on the screen
                            mouse_screen = pygame.Vector2(pygame.mouse.get_pos())
                            if music_rect.collidepoint(mouse_screen):
                                music_muted = not music_muted

                                if music_muted:
                                    pygame.mixer.music.pause()
                                else:
                                    pygame.mixer.music.unpause()

                            # Screen to world: Add how far the camera has scrolled
                            mouse_world = mouse_screen + camera_group.get_camera().offset
                            
                            # Direction from the ant to the cursor
                            direction = mouse_world - player.pos

                            # normalise() fails on a zero-length vector (a click exactly on the ant),\
                            # so only continue when the vector has some length. 
                            if direction.length_squared() > 0:
                                direction = direction.normalize()
                                # Commented out print(direction) and print(ammo)because the terminal builds garbage 
                                # memory/stack overflow or something like that
                                # I'm not pro, don't quote me on terminology!! lululul
                                # print(direction)
                                player.face_towards(direction)
                                player.start_shooting()
                                shooting.fire(player.pos, direction)
                                player.ammo -= 1
                                # print(player.ammo)

        # Read the keyboard state every frame and pass it to the player. Holding a
        # key moves continuously; the player switches to run while held and idle on
        # release. Movement logic lives in player_obj, so the loop stays short.
        keys = pygame.key.get_pressed()

        moving = (
            keys[pygame.K_w] or
            keys[pygame.K_a] or
            keys[pygame.K_s] or
            keys[pygame.K_d]
        )

        if moving:
            if not walk_channel.get_busy():
                walk_sound = random.choice(walking_sounds)
                if not music_muted:
                    walk_channel.play(walk_sound)
        else:
            walk_channel.stop()

        # for boundary in boundaries:
        #     if player.is_near(boundary):
        #         print("you are near boundary")
        #         player.push_back(boundary)
        
        player.move(dt, keys, boundaries, boxes, alcohol_bottle)

        reward = player.last_reward
        # check_collision returns the reward string when a fresh box is opened.
        # Pass it to the popup so the icon appears in the corner.
        if reward == "whiskey":
            # Do not win at once: open the chest and show the bottle first.
            chest = next((b for b in boxes if b.artwork != b.type), None)
            if chest is not None and not bottle_reveal.active:
                bottle_reveal.start(chest.rect)
        
        elif reward:
                if not music_muted:
                    cardboard_box.play()
                reward_popup.show(reward)
                player.last_reward = None
        # Clear the reward after processing it
        if reward:
            player.last_reward = None

        # fill the screen with a colour to wipe away anything from last frame
        screen.fill(BG_COLOR)

        # Advance the player's animation, then draw every sprite (player + map)
        # in one y-sorted pass through the camera.
        for box in boxes:
            box.update_animation()
        
        player.update_animation()

        # Spawn enemies
        # Spiders freeze while the bottle is shown.
        if not bottle_reveal.active:
            camera_group.spawn_enemy()

        # Update enemies
        for spider in camera_group.enemy_pool.get_activated_enemies():
            if not spider.dying:
                if not bottle_reveal.active:
                    spider.move(dt, player)
            spider.update_animation()

        # Keep the spiders from chasing in one line or stacking on each other.
        if not bottle_reveal.active:
            camera_group.enemy_pool.spread_out(SPIDER_SPREAD_DISTANCE)

        # A spider bit the ant this frame: start the red flash, then clear the flag.
        if player.just_hit:
            if not music_muted:
                ouch.play()
            damage_flash.trigger()
            player.just_hit = False

        camera_group.custom_draw(player)

        # Move and draw the bullets. This comes after custom_draw because that call
        # updates the camera, and bullets need the camera offset to be drawn in the
        # right place on screen.
        shooting.update(dt)
        for bullet in shooting.bullets:
            bullet.draw(screen, camera_group.get_camera().offset)

        # The bottle floating out of the chest (drawn over the world). When the
        # moment is over, whiskey_found makes the next frame show Victory.
        bottle_reveal.update()
        bottle_reveal.draw(screen, camera_group.get_camera().offset)
        if bottle_reveal.finished:
            whiskey_found = True

        # Return fully-dead spiders to the pool so they can be reused.
        camera_group.enemy_pool.check_dead()

        for bullet in shooting.bullets[:]:
            for spider in camera_group.enemy_pool.get_activated_enemies():
                if not spider.dying and bullet.hits(spider):
                    spider.kill_spider()
                    if not music_muted:
                        squash.play()
                    if perma_multiplier == 0:
                        score.give_points(2, multiplier)
                    else:
                        score.give_points(2, perma_multiplier)
                    shooting.bullets.remove(bullet)
                    break  # one bullet kills one spider; stop checking this bullet

        # -----------------------------------------------------------------------
        # UI elements
        # Red damage flash. Drawn before the popup and HUD so they stay readable.
        damage_flash.update(dt)
        damage_flash.draw(screen)

        # Advance the popup timer and draw it on top of everything.
        reward_popup.update(dt)
        reward_popup.draw(screen)

        # grab song name 
        song = os.path.splitext(os.path.basename(CurrentTrack))[0]
        # Icons/UI (User Interface) - REMEMBER THE FUNC CALLED BELOW IS AT TOP OF THIS FILE (main.py)
        draw_ui(screen, player)
        # ------------------------------------------------------------------------
        
        # flip() the display to put work on screen
        pygame.display.flip()

    # call function to quit
    pygame.quit()
    # --------------------------------------------------------------------------------------------

if __name__ == "__main__":
    asyncio.run(main())