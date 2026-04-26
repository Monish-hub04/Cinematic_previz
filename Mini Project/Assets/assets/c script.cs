using UnityEngine;
using System.IO;
using System.Collections.Generic;

public class SceneGenerator : MonoBehaviour
{
    void Start()
    {
        LoadSceneData();
    }

    void LoadSceneData()
    {
        string path = Application.dataPath + "./scene_output.json";
        string json = File.ReadAllText(path);

        Root data = JsonUtility.FromJson<Root>(json);

        GenerateScene(data);
    }

    void GenerateScene(Root data)
    {
        float sceneOffset = 0f;

        foreach (Scene scene in data.scenes)
        {
            Debug.Log("Generating Scene: " + scene.scene_id);

            // Create floor
            GameObject floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.transform.position = new Vector3(sceneOffset, 0, 0);

            // Create characters
            for (int i = 0; i < scene.characters.Count; i++)
            {
                GameObject character = GameObject.CreatePrimitive(PrimitiveType.Capsule);
                character.name = scene.characters[i];
                character.transform.position = new Vector3(sceneOffset + i * 2, 1, 0);
            }

            // Create props
            for (int i = 0; i < scene.props.Count; i++)
            {
                GameObject prop;

                if (scene.props[i].ToLower().Contains("door"))
                    prop = GameObject.CreatePrimitive(PrimitiveType.Cube);
                else if (scene.props[i].ToLower().Contains("car"))
                    prop = GameObject.CreatePrimitive(PrimitiveType.Cube);
                else
                    prop = GameObject.CreatePrimitive(PrimitiveType.Cylinder);

                prop.name = scene.props[i];
                prop.transform.position = new Vector3(sceneOffset + i * 2, 0.5f, 3);
            }

            sceneOffset += 15f;
        }

        // Create camera
        GameObject cameraObj = new GameObject("SceneCamera");
        Camera cam = cameraObj.AddComponent<Camera>();
        cameraObj.transform.position = new Vector3(5, 6, -10);
        cameraObj.transform.LookAt(Vector3.zero);
    }
}

[System.Serializable]
public class Root
{
    public ScriptMetadata script_metadata;
    public List<Scene> scenes;
}

[System.Serializable]
public class ScriptMetadata
{
    public int total_scenes;
    public List<string> unique_locations;
    public List<string> scene_types;
}

[System.Serializable]
public class Scene
{
    public int scene_id;
    public string scene_type;
    public string location;
    public string time;
    public List<string> characters;
    public List<Dialogue> dialogue;
    public List<string> actions;
    public List<string> props;
}

[System.Serializable]
public class Dialogue
{
    public string speaker;
    public string line;
}