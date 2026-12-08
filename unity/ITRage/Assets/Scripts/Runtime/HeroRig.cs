using UnityEngine;

namespace ITRage.Prototype
{
    // A transform-based stand-in rig, not a skinned or motion-captured character.
    public sealed class HeroRig : MonoBehaviour
    {
        private Transform rightArm, leftArm, rightLeg, leftLeg, weaponSocket, offhandSocket;
        private GameObject currentWeapon, offhandWeapon;
        private readonly Color armor = new Color(.20f, .16f, .14f);
        private readonly Color bronze = new Color(.49f, .32f, .20f);
        private readonly Color steel = new Color(.29f, .34f, .32f);
        private readonly Color teal = new Color(.20f, .72f, .66f);
        private float walkClock;

        public void Build()
        {
            PrimitiveArt.Shape("Body", PrimitiveType.Cube, transform, new Vector3(0, 1.22f, 0), new Vector3(.72f, .9f, .43f), armor);
            PrimitiveArt.Shape("Chestplate", PrimitiveType.Cube, transform, new Vector3(0, 1.28f, .24f), new Vector3(.60f, .55f, .08f), bronze);
            PrimitiveArt.Shape("Core", PrimitiveType.Cube, transform, new Vector3(0, 1.31f, .29f), new Vector3(.15f, .20f, .03f), teal);
            PrimitiveArt.Shape("Head", PrimitiveType.Sphere, transform, new Vector3(0, 1.96f, 0), new Vector3(.38f, .43f, .38f), new Color(.64f, .47f, .36f));
            PrimitiveArt.Shape("Hair", PrimitiveType.Cube, transform, new Vector3(0, 2.13f, -.02f), new Vector3(.37f, .14f, .36f), new Color(.14f, .11f, .10f));
            PrimitiveArt.Shape("Beard", PrimitiveType.Cube, transform, new Vector3(0, 1.86f, .15f), new Vector3(.26f, .12f, .08f), new Color(.16f, .12f, .10f));
            rightArm = PrimitiveArt.Joint("Right shoulder", transform, new Vector3(.48f, 1.57f, 0));
            leftArm = PrimitiveArt.Joint("Left shoulder", transform, new Vector3(-.48f, 1.57f, 0));
            MakeArm(rightArm); MakeArm(leftArm);
            rightLeg = PrimitiveArt.Joint("Right hip", transform, new Vector3(.22f, .79f, 0));
            leftLeg = PrimitiveArt.Joint("Left hip", transform, new Vector3(-.22f, .79f, 0));
            MakeLeg(rightLeg); MakeLeg(leftLeg);
            weaponSocket = PrimitiveArt.Joint("Right hand socket", rightArm, new Vector3(0, -.68f, .05f));
            offhandSocket = PrimitiveArt.Joint("Left hand socket", leftArm, new Vector3(0, -.68f, .05f));
            Equip(WeaponKind.Sword);
        }

        private void MakeArm(Transform arm)
        {
            PrimitiveArt.Shape("Pauldron", PrimitiveType.Sphere, arm, Vector3.zero, new Vector3(.38f, .25f, .38f), bronze);
            PrimitiveArt.Shape("Arm", PrimitiveType.Cube, arm, new Vector3(0, -.34f, 0), new Vector3(.25f, .65f, .26f), steel);
            PrimitiveArt.Shape("Gauntlet", PrimitiveType.Cube, arm, new Vector3(0, -.62f, 0), new Vector3(.28f, .20f, .29f), armor);
        }

        private void MakeLeg(Transform leg)
        {
            PrimitiveArt.Shape("Leg", PrimitiveType.Cube, leg, new Vector3(0, -.34f, 0), new Vector3(.26f, .68f, .28f), armor);
            PrimitiveArt.Shape("Boot", PrimitiveType.Cube, leg, new Vector3(0, -.70f, .08f), new Vector3(.29f, .18f, .43f), bronze);
        }

        public void Equip(WeaponKind kind)
        {
            if (currentWeapon != null) Destroy(currentWeapon);
            if (offhandWeapon != null) Destroy(offhandWeapon);
            currentWeapon = new GameObject(kind + " weapon");
            currentWeapon.transform.SetParent(weaponSocket, false);
            offhandWeapon = new GameObject("Offhand");
            offhandWeapon.transform.SetParent(offhandSocket, false);
            if (kind == WeaponKind.Sword)
            {
                PrimitiveArt.Shape("Hilt", PrimitiveType.Cube, currentWeapon.transform, new Vector3(0, 0, .14f), new Vector3(.12f, .12f, .37f), bronze);
                PrimitiveArt.Shape("Video card blade", PrimitiveType.Cube, currentWeapon.transform, new Vector3(0, 0, .68f), new Vector3(.22f, .10f, .90f), teal);
                PrimitiveArt.Shape("Lion shield placeholder", PrimitiveType.Cube, offhandWeapon.transform, new Vector3(-.12f, .18f, .10f), new Vector3(.52f, .65f, .12f), bronze);
                PrimitiveArt.Shape("Shield emblem", PrimitiveType.Cube, offhandWeapon.transform, new Vector3(-.12f, .18f, .17f), new Vector3(.16f, .20f, .04f), teal);
            }
            else if (kind == WeaponKind.Pistols)
            {
                BuildPistol(currentWeapon.transform); BuildPistol(offhandWeapon.transform);
            }
            else
            {
                PrimitiveArt.Shape("Terminal", PrimitiveType.Cube, currentWeapon.transform, new Vector3(0, .20f, .15f), new Vector3(.52f, .50f, .12f), armor);
                PrimitiveArt.Shape("Display", PrimitiveType.Cube, currentWeapon.transform, new Vector3(0, .20f, .22f), new Vector3(.42f, .38f, .03f), teal);
            }
        }

        private void BuildPistol(Transform root)
        {
            PrimitiveArt.Shape("Grip", PrimitiveType.Cube, root, new Vector3(0, 0, .04f), new Vector3(.14f, .25f, .15f), bronze);
            PrimitiveArt.Shape("Barrel", PrimitiveType.Cube, root, new Vector3(0, .09f, .27f), new Vector3(.18f, .16f, .48f), steel);
        }

        public void Animate(float moving, float attack, WeaponKind weapon)
        {
            walkClock += Time.deltaTime * 9f * moving;
            float walk = Mathf.Sin(walkClock) * 32f * moving;
            rightLeg.localRotation = Quaternion.Euler(walk, 0, 0);
            leftLeg.localRotation = Quaternion.Euler(-walk, 0, 0);
            float swing = Mathf.Sin(Mathf.Clamp01(attack) * Mathf.PI);
            float rightX = -walk * .6f, leftX = walk * .6f, rightY = 0f;
            if (weapon == WeaponKind.Sword) { rightX -= 70f * swing; rightY = 70f * swing; }
            else if (weapon == WeaponKind.Pistols) { rightX = -75f - 15f * swing; leftX = -75f + 10f * swing; }
            else { rightX = -55f - 20f * swing; leftX = -30f; }
            rightArm.localRotation = Quaternion.Euler(rightX, rightY, 0);
            leftArm.localRotation = Quaternion.Euler(leftX, 0, 0);
        }
    }
}
