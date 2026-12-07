# 3D Raycaster Project
This is a basic 3D game where two players on the same device try to collect as many coins as possible! 

## Gameplay
### Movement
Player 1 uses wasd to move around, where 'w' moves forwards, 's' moves backwards, and 'a' and 'd' turn the player left and right respectively.

Player 2 uses arrow keys to move around, where 'up' moves forwards, 'down' moves backwards, and 'left' and 'right' turn the player left and right respectively.

### Shop
There is an upgrade shop for each player, accessed by pressing 'r' and 'p' for player 1 and 2 respectively. In the shop, you can pay the coins you have collected to be able to move faster and/or turn sharper. 

The base price is 25 coins, but with every upgrade you buy, the next becomes 25 coins more expensive!

### Score
Every time you collect a coin by, well, running into it, you get a point! There are 100 coins on the ground at all times, and they instantly regenerate whenever you hit them.

### Settings Page
There is also a settings page, where you can adjust the visual quality/memory of the game to your liking. What this actually adjusts is the depth of the rays cast, with lower numbers being more precise but taking longer to load due to the number of rays, and higher numbers being less precise and more blocky, but much faster in general to play and load.

## Raycasting
### How it works
In a raycaster, the code converts a 2d map into 3d visuals. Essentially, the raycaster looks at a map, which is a list of lists like this:

[1, 1, 1, 1, 1, 1, 1, 1],

[1, 0, 0, 0, 0, 0, 0, 1],

[1, 0, 1, 0, 0, 1, 0, 1],

[1, 0, 1, 0, 0, 0, 0, 1],

[1, 0, 0, 0, 1, 1, 0, 1],

[1, 0, 0, 0, 0, 0, 0, 1],

[1, 1, 1, 1, 1, 1, 1, 1]

This map is converted into a coordinate list, with each number being a chunk of the map. For example, (1.5, 1.5) would be in the exact middle of the topleft 0.

Once you have a coordinate list, the player's x and y is set somewhere in this map. They are a single dot, essentially, facing a certain angle. From this dot, a number of rays (150) are sent out evenly spaced across a 60 degree field of view, and they move forward pixel by pixel using a for loop, until the ray hits something it is told to show. For example, if it lands in a section of the map marked 1, it checks how far it has went and draws a vertical line there corresponding to how far it has went, to simulate depth - the farther it has went, the shorter the line.

### Shading
The shading of the walls corresponds to how far the ray has went, so it basically corresponds directly to the height of the line drawn. The farther it has went, the darker the line.

### Sprite Drawing
The sprites, like coins and the other players, are drawn in the same method as the walls. It's whatever the ray hit first that it draws, to simulate item layering/ordering.

### Collision
Coin collection is based off a distance check between the player's coordinates and the coin's coordinates, since actual collision can't be checked through a py.rect.colliderect() anymore in 3D. 

Wall collision works similarly, but it checks both if you are currently colliding with a wall and if moving will collide you with a wall.

### Background
The background is quite literally two rectangles split at the halfway point of the screen. Really simple.

### Splitscreen
Because of the two screens side by side, two raycasters have to run simultaneously. It's not a big issue in terms of memory unless your settings choice for memory is really low.

## Closing Notes
### Program
This was made in pygame, with no extra extensions/modules imported other than pygame, sys, math, and random. This is actually only my 6th pygame game ever, and my first 3D one!

### Running the Game
To run this, open the release and click the .exe file. It only works on Windows, unfortunately...
