using UnityEngine;
using UnityEngine.UI;
using System.Collections;

public class SceneLoader : MonoBehaviour
{
    public TextAsset sceneJson;
    public Text sceneInfoText;

    void Start()
    {
        ScriptData data = JsonUtility.FromJson<ScriptData>(sceneJson.text);
        SceneData[] scenes = data.scenes;

        LoadScene(scenes[0]); 
    }

    void LoadScene(SceneData scene)
    {
        //---------------- FLOOR ----------------
        GameObject floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
        floor.transform.localScale = new Vector3(5, 1, 5);

        //---------------- LIGHTING ----------------
        RenderSettings.ambientLight =
            scene.time_of_day == "NIGHT"
                ? new Color(0.2f, 0.2f, 0.3f)
                : Color.white;

        //---------------- CHARACTER ----------------
        GameObject character = GameObject.CreatePrimitive(PrimitiveType.Capsule);
        character.name = scene.characters[0];
        character.transform.position = new Vector3(0, 1f, 0);

        //---------------- LABEL ----------------
        GameObject label = new GameObject("Label");
        label.transform.SetParent(character.transform);
        label.transform.localPosition = new Vector3(0, 1.5f, 0);

        TextMesh text = label.AddComponent<TextMesh>();
        text.text = character.name;
        text.characterSize = 0.2f;
        text.anchor = TextAnchor.MiddleCenter;

        //---------------- PROP ----------------
        if (scene.props.Length > 0)
        {
            GameObject prop = GameObject.CreatePrimitive(PrimitiveType.Cube);
            prop.name = scene.props[0];
            prop.transform.SetParent(character.transform);
            prop.transform.localPosition = new Vector3(0.3f, 1f, 0.2f);
            prop.transform.localScale = Vector3.one * 0.3f;
        }

        //---------------- MOTION ----------------
        if (scene.motion == "WALK")
        {
            StartCoroutine(Walk(character));
        }

        //---------------- CAMERA ----------------
        SetupCamera(scene);

        //---------------- UI ----------------
        if (sceneInfoText != null)
        {
            sceneInfoText.text =
                "Scene " + scene.scene_id + "\n" +
                scene.location + "\nAction: " + scene.motion;
        }
    }

    IEnumerator Walk(GameObject character)
    {
        Vector3 start = character.transform.position;
        Vector3 end = start + new Vector3(0, 0, 5f);

        float t = 0;
        while (t < 1)
        {
            t += Time.deltaTime * 0.3f;
            character.transform.position = Vector3.Lerp(start, end, t);
            yield return null;
        }
    }

    void SetupCamera(SceneData scene)
    {
        Camera cam = Camera.main;
        if (cam == null) return;

        float dist = scene.camera.angle == "CLOSE_UP" ? 3f : 8f;
        cam.transform.position = new Vector3(0, 3, -dist);
        cam.transform.LookAt(Vector3.zero);
    }
}