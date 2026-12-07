using System.IO;
using ITRage.Prototype;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITRage.Editor
{
    public static class PrototypeSceneBuilder
    {
        private const string ScenePath = "Assets/Scenes/ITRagePrototype.unity";

        [MenuItem("Tools/IT Rage/Create Prototype Scene")]
        public static void CreateScene()
        {
            if (File.Exists(ScenePath) && !EditorUtility.DisplayDialog(
                "IT RAGE", "Recreate the prototype scene? Existing changes in that scene will be overwritten.", "Recreate", "Cancel"))
                return;

            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            Directory.CreateDirectory("Assets/Scenes");
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var root = new GameObject("IT RAGE Prototype");
            root.AddComponent<PrototypeGame>();
            if (!EditorSceneManager.SaveScene(scene, ScenePath))
            {
                Debug.LogError("Could not save the IT RAGE prototype scene.");
                return;
            }
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
            Debug.Log("IT RAGE prototype scene created. Press Play.");
        }
    }
}
