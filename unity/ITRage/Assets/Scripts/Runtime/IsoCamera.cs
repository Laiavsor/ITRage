using UnityEngine;

namespace ITRage.Prototype
{
    public sealed class IsoCamera : MonoBehaviour
    {
        public Transform Target;
        private void LateUpdate()
        {
            if (Target == null) return;
            Quaternion rotation = Quaternion.Euler(50f, 45f, 0);
            transform.rotation = rotation;
            transform.position = Target.position - rotation * Vector3.forward * 22f;
        }
    }
}
