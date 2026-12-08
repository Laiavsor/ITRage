using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITRage.Prototype
{
    public sealed class PrototypeGame : MonoBehaviour
    {
        public readonly List<EnemyUnit> Enemies = new List<EnemyUnit>();
        public bool IsOver { get; private set; }
        public bool IsPaused { get; private set; }
        private HeroController hero;
        private float motivation = 100f, invulnerable, elapsed, nextSpawn = 2f, noticeTimer;
        private bool advance = true;
        private int defeats;
        private string notice = "";
        private GUIStyle heading, body, noticeStyle;

        private void Start()
        {
            BuildLighting();
            BuildArena();
            var cameraObject = new GameObject("Isometric camera");
            cameraObject.tag = "MainCamera";
            var camera = cameraObject.AddComponent<Camera>();
            camera.orthographic = true;
            camera.orthographicSize = 11f;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(.035f, .045f, .05f);
            cameraObject.AddComponent<AudioListener>();
            var player = new GameObject("Andrew - placeholder rig");
            player.transform.position = Vector3.zero;
            hero = player.AddComponent<HeroController>();
            hero.Initialize(this, camera);
            var follow = cameraObject.AddComponent<IsoCamera>();
            follow.Target = player.transform;
        }

        private void BuildLighting()
        {
            RenderSettings.ambientLight = new Color(.28f, .31f, .31f);
            RenderSettings.fog = true;
            RenderSettings.fogColor = new Color(.035f, .045f, .05f);
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogStartDistance = 30f;
            RenderSettings.fogEndDistance = 65f;
            var sun = new GameObject("Cold overhead light");
            var light = sun.AddComponent<Light>();
            light.type = LightType.Directional;
            light.color = new Color(.72f, .80f, .77f);
            light.intensity = 1f;
            sun.transform.rotation = Quaternion.Euler(50f, -30f, 0);
        }

        private void BuildArena()
        {
            var stage = new GameObject("Placeholder office floor");
            PrimitiveArt.Shape("Floor", PrimitiveType.Cube, stage.transform, new Vector3(0, -.12f, 0), new Vector3(40, .2f, 40), new Color(.13f, .15f, .15f));
            for (int i = -18; i <= 18; i += 3)
            {
                PrimitiveArt.Shape("Floor seam X", PrimitiveType.Cube, stage.transform, new Vector3(i, -.005f, 0), new Vector3(.035f, .02f, 40), new Color(.21f, .22f, .21f));
                PrimitiveArt.Shape("Floor seam Z", PrimitiveType.Cube, stage.transform, new Vector3(0, -.005f, i), new Vector3(40, .02f, .035f), new Color(.21f, .22f, .21f));
            }
            Color wall = new Color(.20f, .17f, .16f);
            for (int i = -18; i <= 18; i += 6)
            {
                BuildServer(stage.transform, new Vector3(i, 0, 19f));
                BuildServer(stage.transform, new Vector3(i, 0, -19f));
            }
            PrimitiveArt.Shape("West wall", PrimitiveType.Cube, stage.transform, new Vector3(-20, 1.5f, 0), new Vector3(.5f, 3, 40), wall);
            PrimitiveArt.Shape("East wall", PrimitiveType.Cube, stage.transform, new Vector3(20, 1.5f, 0), new Vector3(.5f, 3, 40), wall);
        }

        private void BuildServer(Transform parent, Vector3 position)
        {
            var rack = PrimitiveArt.Joint("Server rack", parent, position);
            PrimitiveArt.Shape("Cabinet", PrimitiveType.Cube, rack, new Vector3(0, 1.5f, 0), new Vector3(1.3f, 3f, .8f), new Color(.10f, .12f, .12f));
            for (int i = 0; i < 4; i++)
                PrimitiveArt.Shape("Status light", PrimitiveType.Cube, rack, new Vector3(-.35f, .7f + i * .5f, -.42f), new Vector3(.13f, .08f, .04f), new Color(.25f, .65f, .58f));
        }

        private void Update()
        {
            if (Input.GetKeyDown(KeyCode.Escape) && !IsOver) IsPaused = !IsPaused;
            if (IsOver)
            {
                if (Input.GetKeyDown(KeyCode.R)) SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
                return;
            }
            if (IsPaused) return;
            elapsed += Time.deltaTime;
            invulnerable = Mathf.Max(0, invulnerable - Time.deltaTime);
            noticeTimer = Mathf.Max(0, noticeTimer - Time.deltaTime);
            nextSpawn -= Time.deltaTime;
            if (nextSpawn <= 0f && Enemies.Count < 35)
            {
                SpawnEnemy();
                nextSpawn = Mathf.Max(.45f, 1.8f - elapsed * .008f);
            }
        }

        private void SpawnEnemy()
        {
            if (hero == null) return;
            Vector2 circle = Random.insideUnitCircle.normalized * Random.Range(9f, 15f);
            Vector3 position = hero.transform.position + new Vector3(circle.x, 0, circle.y);
            position.x = Mathf.Clamp(position.x, -18f, 18f);
            position.z = Mathf.Clamp(position.z, -18f, 18f);
            bool manager = elapsed > 20f && Random.value < .25f;
            var actor = new GameObject(manager ? "Manager" : "User");
            actor.transform.position = position;
            var enemy = actor.AddComponent<EnemyUnit>();
            enemy.Initialize(this, hero.transform, (manager ? 85f : 45f) * (1f + elapsed / 300f), manager ? 1.8f : 2.5f, manager);
            Enemies.Add(enemy);
        }

        public void EnemyDefeated(EnemyUnit enemy) { Enemies.Remove(enemy); defeats++; }

        public void HurtHero(float amount)
        {
            if (invulnerable > 0f || IsOver) return;
            motivation -= amount;
            invulnerable = .6f;
            if (motivation > 0f) return;
            if (advance)
            {
                advance = false;
                motivation = 100f;
                invulnerable = 1.5f;
                notice = "AVANS: motivation restored!";
                noticeTimer = 3f;
            }
            else { motivation = 0f; IsOver = true; }
        }

        public void HitCone(Vector3 origin, Vector3 forward, float range, float damage)
        {
            for (int i = Enemies.Count - 1; i >= 0; i--)
            {
                var enemy = Enemies[i];
                if (enemy == null) continue;
                Vector3 delta = enemy.transform.position - origin;
                delta.y = 0;
                if (delta.magnitude <= range && Vector3.Dot(forward, delta.normalized) > .45f) enemy.Damage(damage);
            }
        }

        public void HitRadius(Vector3 origin, float radius, float damage)
        {
            for (int i = Enemies.Count - 1; i >= 0; i--)
            {
                var enemy = Enemies[i];
                if (enemy != null && Vector3.Distance(enemy.transform.position, origin) <= radius) enemy.Damage(damage);
            }
        }

        public void SpawnProjectile(Vector3 position, Vector3 direction, float damage, bool area)
        {
            var ball = PrimitiveArt.Shape(area ? "Terminal pulse" : "Pistol shot", PrimitiveType.Sphere, null, position,
                Vector3.one * (area ? .45f : .18f), area ? new Color(.25f, .9f, .8f) : new Color(1f, .65f, .3f));
            ball.AddComponent<Projectile>().Initialize(this, direction, damage, area);
        }

        private void OnGUI()
        {
            if (hero == null) return;
            if (heading == null)
            {
                heading = new GUIStyle(GUI.skin.label) { fontSize = 20, fontStyle = FontStyle.Bold };
                heading.normal.textColor = new Color(.93f, .8f, .67f);
                body = new GUIStyle(GUI.skin.label) { fontSize = 14, wordWrap = true };
                body.normal.textColor = new Color(.86f, .85f, .8f);
                noticeStyle = new GUIStyle(heading) { alignment = TextAnchor.MiddleCenter };
            }
            GUI.Box(new Rect(16, 16, 400, 155), "");
            GUI.Label(new Rect(28, 24, 380, 25), "IT RAGE / UNITY PROTOTYPE", heading);
            GUI.Label(new Rect(28, 55, 370, 25), "Motivation: " + Mathf.CeilToInt(motivation) + "    Energy: " + Mathf.FloorToInt(hero.Energy), body);
            GUI.Label(new Rect(28, 78, 370, 25), "AVANS: " + (advance ? "READY" : "USED") + "    Defeated: " + defeats, body);
            GUI.Label(new Rect(28, 101, 370, 25), "Weapon: " + hero.Weapon + "    Time: " + Mathf.FloorToInt(elapsed) + " s", body);
            GUI.Label(new Rect(28, 125, 370, 34), "WASD move  |  Mouse aim / LMB attack\n1 sword  |  2 pistols  |  3 terminal  |  Esc pause", body);
            if (noticeTimer > 0) GUI.Label(new Rect(Screen.width / 2f - 220, 35, 440, 40), notice, noticeStyle);
            if (IsPaused || IsOver)
            {
                string text = IsPaused ? "PAUSED — Esc to resume" : "MOTIVATION EXHAUSTED — R to restart";
                GUI.Box(new Rect(Screen.width / 2f - 200, Screen.height / 2f - 38, 400, 76), "");
                GUI.Label(new Rect(Screen.width / 2f - 190, Screen.height / 2f - 28, 380, 56), text, noticeStyle);
            }
        }
    }
}
