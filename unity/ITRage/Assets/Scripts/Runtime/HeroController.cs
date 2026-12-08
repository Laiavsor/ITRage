using UnityEngine;

namespace ITRage.Prototype
{
    public sealed class HeroController : MonoBehaviour
    {
        private PrototypeGame game;
        private HeroRig rig;
        private Camera view;
        private float cooldown, attackRemaining;
        private const float AttackDuration = .30f;
        public WeaponKind Weapon { get; private set; }
        public float Energy { get; private set; } = 100f;

        public void Initialize(PrototypeGame owner, Camera camera)
        {
            game = owner;
            view = camera;
            rig = gameObject.AddComponent<HeroRig>();
            rig.Build();
            Weapon = WeaponKind.Sword;
        }

        private void Update()
        {
            if (game == null || game.IsOver || game.IsPaused) return;
            cooldown = Mathf.Max(0, cooldown - Time.deltaTime);
            attackRemaining = Mathf.Max(0, attackRemaining - Time.deltaTime);
            Energy = Mathf.Min(100f, Energy + Time.deltaTime * 5f);

            if (Input.GetKeyDown(KeyCode.Alpha1)) SwitchWeapon(WeaponKind.Sword);
            if (Input.GetKeyDown(KeyCode.Alpha2)) SwitchWeapon(WeaponKind.Pistols);
            if (Input.GetKeyDown(KeyCode.Alpha3)) SwitchWeapon(WeaponKind.Terminal);

            float x = (Input.GetKey(KeyCode.D) ? 1 : 0) - (Input.GetKey(KeyCode.A) ? 1 : 0);
            float y = (Input.GetKey(KeyCode.W) ? 1 : 0) - (Input.GetKey(KeyCode.S) ? 1 : 0);
            Vector3 cameraForward = Vector3.ProjectOnPlane(view.transform.forward, Vector3.up).normalized;
            Vector3 cameraRight = Vector3.ProjectOnPlane(view.transform.right, Vector3.up).normalized;
            Vector3 movement = Vector3.ClampMagnitude(cameraForward * y + cameraRight * x, 1f);
            Vector3 next = transform.position + movement * (5f * Time.deltaTime);
            next.x = Mathf.Clamp(next.x, -19f, 19f);
            next.z = Mathf.Clamp(next.z, -19f, 19f);
            transform.position = next;

            var plane = new Plane(Vector3.up, Vector3.zero);
            var ray = view.ScreenPointToRay(Input.mousePosition);
            if (plane.Raycast(ray, out float distance))
            {
                Vector3 aim = ray.GetPoint(distance) - transform.position;
                aim.y = 0;
                if (aim.sqrMagnitude > .01f)
                    transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(aim), 16f * Time.deltaTime);
            }
            if (Input.GetMouseButton(0) && cooldown <= 0f) Attack();
            float action = attackRemaining > 0f ? 1f - attackRemaining / AttackDuration : 0f;
            rig.Animate(movement.magnitude, action, Weapon);
        }

        private void SwitchWeapon(WeaponKind next)
        {
            if (next == Weapon) return;
            Weapon = next;
            rig.Equip(next);
            cooldown = 0f;
            attackRemaining = 0f;
        }

        private void Attack()
        {
            if (Weapon == WeaponKind.Terminal && Energy < 12f) return;
            attackRemaining = AttackDuration;
            if (Weapon == WeaponKind.Sword)
            {
                cooldown = .55f;
                game.HitCone(transform.position, transform.forward, 2.8f, 30f);
            }
            else if (Weapon == WeaponKind.Pistols)
            {
                cooldown = .19f;
                game.SpawnProjectile(transform.position + transform.forward * .6f + Vector3.up * 1.1f,
                    transform.forward, 13f, false);
            }
            else
            {
                Energy -= 12f;
                cooldown = .85f;
                game.SpawnProjectile(transform.position + transform.forward * .7f + Vector3.up * 1.2f,
                    transform.forward, 32f, true);
            }
        }
    }
}
