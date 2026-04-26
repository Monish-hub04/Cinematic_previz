using System;

[Serializable]
public class SceneData
{
    public int scene_id;
    public string location;
    public string time_of_day;
    public string mood;
    public string risk;

    public string motion;
    public string held_prop;

    public CameraData camera;
    public string[] characters;
    public string[] props;
}

[Serializable]
public class CameraData
{
    public string angle;
    public string movement;
}
