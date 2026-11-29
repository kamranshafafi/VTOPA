
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

def create_sphere(center, radius, resolution=20):
    """Create points for plotting a sphere"""
    phi = np.linspace(0, np.pi/2, resolution)  # Only upper half (0 to pi/2)
    theta = np.linspace(0, 2*np.pi, resolution)
    phi, theta = np.meshgrid(phi, theta)
    
    x = center[0] + radius * np.sin(phi) * np.cos(theta)
    y = center[1] + radius * np.sin(phi) * np.sin(theta)
    z = center[2] + radius * np.cos(phi)
    
    return x, y, z

def create_ellipsoid(center, radii, resolution=20):
    """Create points for plotting an ellipsoid"""
    phi = np.linspace(0, np.pi/2, resolution)
    theta = np.linspace(0, 2*np.pi, resolution)
    phi, theta = np.meshgrid(phi, theta)
    
    x = center[0] + radii[0] * np.sin(phi) * np.cos(theta)
    y = center[1] + radii[1] * np.sin(phi) * np.sin(theta)
    z = center[2] + radii[2] * np.cos(phi)
    
    return x, y, z

# Set up the figure
fig = plt.figure(figsize=(12, 8))
ax = fig.add_subplot(111, projection='3d')

# Scale factor for Z-axis
z_scale = 10  # To convert from original scale to new scale (0-80)

# Define sphere parameters with larger radii to ensure complete coverage
spheres = [
    ((-2, -2, 0), 6.0, 'red', 'UE₁, B₁'),      # MCS1, SNR1
    ((-2, 2, 0), 6.0, 'purple', 'UE₂, B₂'),    # MCS2, SNR1
    ((0, 0, 0), 5.5, 'blue', 'UE₃, B₃'),       # MCS3, SNR3
    ((2, 2, 0), 5.5, 'orange', 'UE₄, B₄'),     # Changed from yellow to orange
    ((2, -2, 0), 5.5, 'green', 'UE₅, B₅'),     # MCS5, SNR5
]

# Plot each sphere
for (center, radius, color, label) in spheres:
    x, y, z = create_sphere(center, radius)
    z = z * z_scale  # Scale Z coordinates
    ax.plot_surface(x, y, z, color=color, alpha=0.2)
    # Plot UE at sphere origin with matching color
    ax.scatter(center[0], center[1], center[2], color=color, s=100)
    ax.text(center[0], center[1], center[2]+2, label, fontsize=12, color=color)

# Create larger black intersection volume (ellipsoid)
intersection_center = (0, 0, 30.0)  # Scaled Z coordinate
intersection_radii = (1.5, 1.5, 15.0)  # Increased radii for better coverage
x, y, z = create_ellipsoid(intersection_center, intersection_radii)
ax.plot_surface(x, y, z, color='black', alpha=0.9)

# Add 'P_a' label with larger font
ax.text(0, 0, 45, 'Pₐ', fontsize=14, color='black', weight='bold')

# Set labels and title
ax.set_xlabel('X')
ax.set_ylabel('Y')
ax.set_zlabel('Z')
plt.title('3D Network Coverage with Common Intersection Area', fontsize=14)

# Set viewing angle for better visibility
ax.view_init(elev=25, azim=45)

# Set axis limits (adjusted for larger spheres)
ax.set_xlim([-8, 8])
ax.set_ylim([-8, 8])
ax.set_zlim([0, 80])

# Adjust aspect ratio
ax.set_box_aspect([1, 1, 0.5])

plt.show()