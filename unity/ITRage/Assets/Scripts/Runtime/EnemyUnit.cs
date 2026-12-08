using UnityEngine;

namespace ITRage.Prototype
{
    public sealed class EnemyUnit : MonoBehaviour
    {
        private PrototypeGame game;
        private Transform target;
        private float hp, speed, attackCooldown, walkClock;
        private Transform leftLeg, rightLeg;
        private bool dead;

        public void Initialize(PrototypeGame owner, Transform hero, float health, float moveSpeed, bool manager)
        {
            game = owner; target = hero; hp = health; speed = moveSpeed;
            Color coat = manager ? new Color(.39f, .10f, .09f) : new Color(.24f, .28f, .27f);
            PrimitiveArt.Shape("Torso", PrimitiveType.Cube, transform, new Vector3(0, 1.1f, 0), new Vector3(.65f, .8f, .4f), coat);
            PrimitiveArt.Shape("Head", PrimitiveType.Cube, transform, new Vector3(0, 1.76f, 0), new Vector3(.38f, .4f, .38f), new Color(.18f, .21f, .20f));
            PrimitiveArt.Shape("Visor", PrimitiveType.Cube, transform, new Vector3(0, 1.76f, .20f), new Vector3(.29f, .10f, .03f), new Color(.8f, .15f, .10f));
            leftLeg = PrimitiveArt.Joint("Left leg", transform, new Vector3(-.18f, .72f, 0));
            rightLeg = PrimitiveArt.Joint("Right leg", transform, new Vector3(.18f, .72f, 0));
            PrimitiveArt.Shape("Leg", PrimitiveType.Cube, leftLeg, new Vector3(0, -.34f, 0), new Vector3(.22f, .68f, .25f), coat);
            PrimitiveArt.Shape("Leg", PrimitiveType.Cube, rightLeg, new Vector3(0, -.34f, 0), new Vector3(.22f, .68f, .25f), coat);
            PrimitiveArt.Shape("Left arm", PrimitiveType.Cube, transform, new Vector3(-.44f, 1.15f, 0), new Vector3(.2f, .66f, .24f), coat);
            PrimitiveArt.Shape("Right arm", PrimitiveType.Cube, transform, new Vector3(.44f, 1.15f, 0), new Vector3(.2f, .66f, .24f), coat);
            if (manager) PrimitiveArt.Shape("Horns", PrimitiveType.Cube, transform, new Vector3(0, 2f, 0), new Vector3(.8f, .13f, .13f), new Color(.6f, .25f, .18f));
        }

        private void Update()
        {
            if (game == null || target == null || game.IsOver || game.IsPaused || dead) return;
            attackCooldown -= Time.deltaTime;
            Vector3 offset = target.position - transform.position;
            offset.y = 0;
            float distance = offset.magnitude;
            if (distance > .1f) transform.rotation = Quaternion.LookRotation(offset);
            if (distance > 1.3f)
            {
                transform.position += offset.normalized * speed * Time.deltaTime;
                walkClock += Time.deltaTime * 8f;
                float walk = Mathf.Sin(walkClock) * 25f;
                leftLeg.localRotation = Quaternion.Euler(walk, 0, 0);
                rightLeg.localRotation = Quaternion.Euler(-walk, 0, 0);
            }
            else if (attackCooldown <= 0f)
            {
                attackCooldown = 1.1f;
                game.HurtHero(10f);
            }
        }

        public void Damage(float amount)
        {
            if (dead) return;
            hp -= amount;
            if (hp > 0) return;
            dead = true;
            game.EnemyDefeated(this);
            Destroy(gameObject);
        }
    }
}
