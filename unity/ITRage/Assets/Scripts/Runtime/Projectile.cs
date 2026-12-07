using UnityEngine;

namespace ITRage.Prototype
{
    public sealed class Projectile : MonoBehaviour
    {
        private PrototypeGame game;
        private Vector3 direction;
        private float damage, lifetime = 1.5f;
        private bool area;

        public void Initialize(PrototypeGame owner, Vector3 forward, float amount, bool areaDamage)
        {
            game = owner; direction = forward.normalized; damage = amount; area = areaDamage;
        }

        private void Update()
        {
            if (game == null || game.IsPaused || game.IsOver) return;
            float distance = 15f * Time.deltaTime;
            Vector3 start = transform.position;
            Vector3 end = start + direction * distance;
            transform.position = end;
            lifetime -= Time.deltaTime;
            // Swept segment on the horizontal plane, avoiding missed hits at low frame rates.
            Vector2 a = new Vector2(start.x, start.z), b = new Vector2(end.x, end.z);
            Vector2 ab = b - a;
            for (int i = game.Enemies.Count - 1; i >= 0; i--)
            {
                var enemy = game.Enemies[i];
                if (enemy == null) continue;
                Vector2 e = new Vector2(enemy.transform.position.x, enemy.transform.position.z);
                float t = ab.sqrMagnitude > 0 ? Mathf.Clamp01(Vector2.Dot(e - a, ab) / ab.sqrMagnitude) : 0f;
                if ((e - (a + ab * t)).sqrMagnitude > .55f * .55f) continue;
                if (area) game.HitRadius(enemy.transform.position, 2.3f, damage);
                else enemy.Damage(damage);
                Destroy(gameObject);
                return;
            }
            if (lifetime <= 0f) Destroy(gameObject);
        }
    }
}
