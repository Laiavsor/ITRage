using System.Collections.Generic;
using UnityEngine;

namespace ITRage.Prototype
{
    // Placeholder geometry only. Can be replaced by licensed meshes and rigs later.
    public static class PrimitiveArt
    {
        private static readonly Dictionary<Color, Material> Materials = new Dictionary<Color, Material>();

        public static GameObject Shape(string name, PrimitiveType shape, Transform parent,
            Vector3 localPosition, Vector3 localScale, Color color)
        {
            var part = GameObject.CreatePrimitive(shape);
            part.name = name;
            part.transform.SetParent(parent, false);
            part.transform.localPosition = localPosition;
            part.transform.localScale = localScale;
            var collider = part.GetComponent<Collider>();
            if (collider != null) Object.Destroy(collider);
            var renderer = part.GetComponent<Renderer>();
            if (!Materials.TryGetValue(color, out var material) || material == null)
            {
                material = new Material(Shader.Find("Standard"));
                material.color = color;
                Materials[color] = material;
            }
            renderer.sharedMaterial = material;
            return part;
        }

        public static Transform Joint(string name, Transform parent, Vector3 localPosition)
        {
            var joint = new GameObject(name).transform;
            joint.SetParent(parent, false);
            joint.localPosition = localPosition;
            return joint;
        }
    }
}
