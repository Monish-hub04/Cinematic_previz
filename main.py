import os
import json
from scene_parser import parse_scene

def main():
    # Make sure to set GEMINI_API_KEY in your environment before running
    # Example: os.environ["GEMINI_API_KEY"] = "your_api_key_here"
    
    if not os.environ.get("GEMINI_API_KEY"):
        print("Warning: GEMINI_API_KEY is not set. The parsing will fail unless it's provided.")
        # Uncomment and add your API key below for testing purposes:
        # os.environ["GEMINI_API_KEY"] = "AIzaSy..."

    sample_text = (
        "A large red cube sits in the center of the room at 0, 0, 0, scaled by 2. "
        "A glossy blue sphere is floating slightly above and to the right at 3, 2, 0. "
        "The scene is lit by a bright warm sun light from above. "
        "The camera looks at the center from a distance at 0, 5, 10."
    )
    
    print("Testing the Cinematic Pre-Visualization parser with Gemini...")
    print(f"Input text: '{sample_text}'\n")
    
    try:
        scene_data = parse_scene(sample_text)
        print("Successfully parsed scene data:\n")
        print(json.dumps(scene_data, indent=4))
        
        # Save the JSON to a file
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, "scene.json")
        
        with open(output_file, "w") as f:
            json.dump(scene_data, f, indent=4)
            
        print(f"Success! Scene data saved to: {output_file}")
        
        # Call Blender in the background to build and render the scene
        import subprocess
        blender_executable = r"D:\Cinematic-prev\blender.exe"
        blender_script = "blender_builder.py"
        
        print("\nStarting Blender background process to build scene and render video...")
        try:
            # Command: blender -b -P blender_builder.py -- output/scene.json
            subprocess.run([
                blender_executable,
                "-b", # headless mode
                "-P", blender_script,
                "--", output_file
            ], check=True)
            print("\nBlender processing complete!")
            print(f"Check the 'output' directory for 'scene.blend' and 'scene_video.mp4'")
        except subprocess.CalledProcessError as e:
            print(f"\nBlender process failed with error: {e}")
        except FileNotFoundError:
            print(f"\nBlender executable not found at {blender_executable}.")
            print("Please check the path and try again.")
        
    except Exception as e:
        print(f"Error parsing scene: {e}")

if __name__ == "__main__":
    main()
