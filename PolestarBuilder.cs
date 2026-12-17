using System.Collections.Generic;
using UnityEngine;

// Attach to an empty GameObject at (0,0,0) and press Play.
// Car faces +Z. Width = X, height = Y, length = Z.
public class PolestarBuilder : MonoBehaviour
{
    [Range(0, 1)] public float throttle = 0.45f;
    public bool regen, charging;

    class Flow { public bool charge; public Vector3[] pts; public float[] cum; public Transform[] balls; public float[] t; public float len; }

    readonly List<Transform> wheels = new List<Transform>();
    readonly List<Flow> flows = new List<Flow>();
    GameObject body, lid;
    Material ballMat, chargeMat;
    class Lbl { public string text; public Vector3 anchor, offset; }
    readonly List<Lbl> labels = new List<Lbl>();
    Texture2D px; GUIStyle lblStyle;

    static Vector3 P(float len, float h, float wid) { return new Vector3(wid, h, len); }

    // ---------- materials ----------
    Material Mat(Color c, float metal = 0.3f, float smooth = 0.5f, bool transp = false)
    {
        var sh = Shader.Find("Universal Render Pipeline/Lit");
        bool urp = sh != null;
        if (!urp) sh = Shader.Find("Standard");
        var m = new Material(sh); m.color = c;
        m.SetFloat("_Metallic", metal); m.SetFloat(urp ? "_Smoothness" : "_Glossiness", smooth);
        if (transp)
        {
            if (urp) { m.SetFloat("_Surface", 1); m.SetFloat("_Blend", 0); m.SetOverrideTag("RenderType", "Transparent"); m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT"); }
            else { m.SetFloat("_Mode", 3); m.EnableKeyword("_ALPHABLEND_ON"); }
            m.SetInt("_SrcBlend", 5); m.SetInt("_DstBlend", 10); m.SetInt("_ZWrite", 0); m.renderQueue = 3000;
        }
        return m;
    }

    GameObject Prim(PrimitiveType t, string n, Transform parent, Vector3 pos, Vector3 scale, Material m, Vector3? euler = null)
    {
        var g = GameObject.CreatePrimitive(t); g.name = n;
        Destroy(g.GetComponent<Collider>());
        g.transform.SetParent(parent, false);
        g.transform.localPosition = pos; g.transform.localScale = scale;
        if (euler.HasValue) g.transform.localRotation = Quaternion.Euler(euler.Value);
        g.GetComponent<Renderer>().sharedMaterial = m;
        return g;
    }
    GameObject Box(string n, Transform p, Vector3 pos, Vector3 size, Material m) { return Prim(PrimitiveType.Cube, n, p, pos, size, m); }
    // cylinder lying along X (the axle direction): length along X, diameter in Y/Z
    GameObject AxleCyl(string n, Transform p, Vector3 pos, float dia, float length, Material m)
    { return Prim(PrimitiveType.Cylinder, n, p, pos, new Vector3(dia, length / 2f, dia), m, new Vector3(0, 0, 90)); }

    // ---------- curves ----------
    static Vector3[] Catmull(Vector3[] p, int per = 10)
    {
        var o = new List<Vector3>();
        for (int i = 0; i < p.Length - 1; i++)
        {
            Vector3 p0 = p[Mathf.Max(i - 1, 0)], p1 = p[i], p2 = p[i + 1], p3 = p[Mathf.Min(i + 2, p.Length - 1)];
            for (int k = 0; k < per; k++)
            {
                float t = k / (float)per, t2 = t * t, t3 = t2 * t;
                o.Add(0.5f * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3));
            }
        }
        o.Add(p[p.Length - 1]);
        return o.ToArray();
    }

    LineRenderer Line(string n, Vector3[] pts, float width, Color c, bool loop = false)
    {
        var g = new GameObject(n); g.transform.SetParent(transform, false);
        var lr = g.AddComponent<LineRenderer>();
        lr.useWorldSpace = false; lr.positionCount = pts.Length; lr.SetPositions(pts);
        lr.startWidth = lr.endWidth = width; lr.numCapVertices = 4; lr.loop = loop;
        lr.material = new Material(Shader.Find("Sprites/Default")); lr.startColor = lr.endColor = c;
        return lr;
    }

    void Cable(Vector3[] ctrl, Color c, float w = 0.05f, bool charge = false)
    {
        var pts = Catmull(ctrl);
        Line("Cable", pts, w, c);
        var f = new Flow { charge = charge, pts = pts, cum = new float[pts.Length], balls = new Transform[5], t = new float[5] };
        for (int i = 1; i < pts.Length; i++) f.cum[i] = f.cum[i - 1] + Vector3.Distance(pts[i - 1], pts[i]);
        f.len = f.cum[pts.Length - 1];
        for (int i = 0; i < 5; i++)
        {
            f.balls[i] = Prim(PrimitiveType.Sphere, "Pulse", transform, Vector3.zero, Vector3.one * 0.09f, charge ? chargeMat : ballMat).transform;
            f.t[i] = i / 5f;
        }
        flows.Add(f);
    }

    // ---------- build ----------
    void Start()
    {
        ballMat = Mat(new Color(1f, 0.89f, 0.42f), 0f, 0.9f);
        chargeMat = Mat(new Color(0.25f, 1f, 0.45f), 0f, 0.9f);
        var steel = Mat(new Color(0.66f, 0.69f, 0.72f), 0.8f, 0.6f);
        var dark = Mat(new Color(0.16f, 0.18f, 0.21f), 0.2f, 0.3f);
        var blue = Mat(new Color(0.12f, 0.43f, 0.88f), 0.1f, 0.8f);
        var copper = Mat(new Color(0.76f, 0.48f, 0.23f), 0.9f, 0.6f);
        var orange = new Color(1f, 0.48f, 0.1f);
        var cool = new Color(0.18f, 0.56f, 1f);

        // ground
        Prim(PrimitiveType.Plane, "Ground", transform, Vector3.zero, Vector3.one * 1.2f, Mat(new Color(0.27f, 0.3f, 0.34f), 0f, 0.05f));

        // chassis rails and cross members
        foreach (float x in new[] { 0.68f, -0.68f }) Box("Rail", transform, P(0, 0.32f, x), new Vector3(0.08f, 0.12f, 2.6f), steel);
        foreach (float z in new[] { 1.15f, -1.15f }) Box("Cross", transform, P(z, 0.32f, 0), new Vector3(1.4f, 0.1f, 0.08f), steel);

        // battery: tray, 6x3 cell modules, lid over the rear half
        Box("Battery Tray", transform, P(0, 0.34f, 0), new Vector3(1.28f, 0.1f, 2.3f), dark);
        for (int i = 0; i < 6; i++) for (int j = 0; j < 3; j++)
                Box("Cell", transform, P(-0.95f + i * 0.38f, 0.46f, -0.4f + j * 0.4f), new Vector3(0.36f, 0.14f, 0.36f), blue);
        lid = new GameObject("Battery Lid"); lid.transform.SetParent(transform, false);
        var lm = Mat(new Color(0.71f, 0.74f, 0.77f), 0.8f, 0.6f);
        Box("Lid A", lid.transform, P(-0.86f, 0.57f, 0), new Vector3(1.22f, 0.05f, 0.57f), lm);
        Box("Lid B", lid.transform, P(-0.29f, 0.57f, 0), new Vector3(1.22f, 0.05f, 0.57f), lm);

        // front (+1) and rear (-1) drive units
        foreach (int s in new[] { 1, -1 }) BuildUnit(s, steel, dark, copper, orange);

        // cooling system (front)
        Box("Radiator", transform, P(2.05f, 0.58f, 0), new Vector3(0.95f, 0.55f, 0.1f), Mat(new Color(0.08f, 0.09f, 0.11f), 0.2f, 0.2f));
        for (int i = 0; i < 8; i++) Box("Fin", transform, P(2.05f, 0.58f, 0), new Vector3(0.015f, 0.5f, 0.11f), steel).transform.localPosition = P(2.05f, 0.58f, -0.4f + i * 0.115f);
        Line("Coolant 1", Catmull(new[] { P(2.0f, 0.8f, 0.35f), P(1.8f, 0.9f, 0.3f), P(1.65f, 0.7f, 0.45f), P(1.5f, 0.7f, 0.4f) }), 0.06f, cool);
        Line("Coolant 2", Catmull(new[] { P(2.0f, 0.4f, -0.3f), P(1.8f, 0.35f, -0.45f), P(1.6f, 0.3f, -0.3f), P(1.5f, 0.45f, 0) }), 0.06f, cool);
        Line("Coolant 3", Catmull(new[] { P(2.0f, 0.6f, 0.35f), P(1.75f, 0.5f, 0.55f), P(1.55f, 0.6f, 0.55f) }), 0.06f, cool);
        Prim(PrimitiveType.Cylinder, "Reservoir", transform, P(1.8f, 0.5f, -0.45f), new Vector3(0.2f, 0.12f, 0.2f), Mat(new Color(0.81f, 0.93f, 1f, 0.6f), 0f, 0.9f, true));
        Box("Front Motor Disconnect", transform, P(1.22f, 0.42f, -0.32f), Vector3.one * 0.2f, Mat(new Color(0.79f, 0.64f, 0.29f), 0.9f, 0.7f));

        // transparent body
        body = new GameObject("Body"); body.transform.SetParent(transform, false);
        var glass = Mat(new Color(1f, 1f, 1f, 0.18f), 0f, 0.95f, true);
        Box("Lower", body.transform, P(0, 0.62f, 0), new Vector3(1.9f, 0.7f, 4.8f), glass);
        Box("Cabin", body.transform, P(-0.3f, 1.3f, 0), new Vector3(1.7f, 0.5f, 2.2f), glass);
        Prim(PrimitiveType.Cube, "Windshield", body.transform, P(0.95f, 1.2f, 0), new Vector3(1.7f, 0.05f, 1.0f), glass, new Vector3(35, 0, 0));
        Prim(PrimitiveType.Cube, "Rear Glass", body.transform, P(-1.55f, 1.2f, 0), new Vector3(1.7f, 0.05f, 1.0f), glass, new Vector3(-30, 0, 0));

        // on-board charger, charging port (rear, camera side) and the cables inside the car
        Box("On-Board Charger", transform, P(-1.75f, 0.62f, -0.72f), new Vector3(0.3f, 0.2f, 0.3f), Mat(new Color(1f, 0.55f, 0.2f), 0.4f, 0.5f));
        AxleCyl("Charging Port", transform, P(-1.9f, 0.75f, -0.96f), 0.16f, 0.05f, Mat(new Color(0.08f, 0.08f, 0.09f), 0.3f, 0.4f));
        AxleCyl("Port Ring", transform, P(-1.9f, 0.75f, -0.985f), 0.2f, 0.02f, Mat(new Color(0.2f, 0.9f, 0.45f), 0f, 0.8f));
        Cable(new[] { P(-1.9f, 0.75f, -0.93f), P(-1.85f, 0.7f, -0.82f), P(-1.75f, 0.64f, -0.72f) }, orange, 0.05f, true);
        Cable(new[] { P(-1.75f, 0.56f, -0.72f), P(-1.5f, 0.47f, -0.56f), P(-1.15f, 0.44f, -0.4f) }, orange, 0.05f, true);

        // charging station beside the car, with a cable running to the port
        float sx = -2.7f, sl = -1.9f;
        Box("Station Base", transform, P(sl, 0.05f, sx), new Vector3(0.7f, 0.1f, 0.7f), dark);
        Box("Station Pillar", transform, P(sl, 0.8f, sx), new Vector3(0.3f, 1.5f, 0.3f), Mat(new Color(0.9f, 0.92f, 0.94f), 0.2f, 0.6f));
        Box("Station Head", transform, P(sl, 1.5f, sx), new Vector3(0.5f, 0.55f, 0.35f), Mat(new Color(0.12f, 0.14f, 0.17f), 0.3f, 0.6f));
        Box("Station Screen", transform, P(sl, 1.55f, sx + 0.26f), new Vector3(0.02f, 0.28f, 0.22f), Mat(new Color(0.2f, 0.9f, 0.45f), 0f, 0.9f));
        Cable(new[] { P(sl, 1.3f, sx + 0.3f), P(sl, 0.9f, sx + 0.5f), P(sl, 0.4f, sx + 0.9f), P(sl, 0.35f, -1.7f), P(sl, 0.6f, -1.2f), P(sl, 0.75f, -1.0f) },
              new Color(0.12f, 0.12f, 0.13f), 0.07f, true);

        // labels (drawn on screen at a fixed size)
        Label("Inverter — DC to AC", P(1.25f, 0.9f, 0.2f), new Vector3(0f, 1.0f, 0.7f));
        Label("Front electric motor", P(1.4f, 0.58f, 0.5f), new Vector3(0.5f, 1.55f, 0.3f));
        Label("Cooling system", P(2.05f, 0.58f, 0f), new Vector3(-0.2f, 0.5f, 0.9f));
        Label("High-voltage cables", P(1.3f, 0.72f, 0.3f), new Vector3(-1.0f, 0.1f, 0.5f));
        Label("Front motor disconnect", P(1.22f, 0.42f, -0.32f), new Vector3(-1.1f, 0f, 0.3f));
        Label("100 kWh battery pack", P(-0.2f, 0.6f, 0), new Vector3(0, 1.9f, 0));
        Label("Rear electric motor", P(-1.4f, 0.58f, 0.5f), new Vector3(0.5f, 1.55f, -0.3f));
        Label("Reduction gear & differential", P(-1.4f, 0.4f, -0.15f), new Vector3(-1.1f, 0.5f, -0.8f));
        Label("Drive shafts", P(-1.4f, 0.36f, 0.5f), new Vector3(-1.0f, 0f, -0.9f));
        Label("Charging port", P(-1.9f, 0.75f, -0.96f), new Vector3(-0.4f, 0.8f, -0.6f));
        Label("AC charging station", P(sl, 1.6f, sx), new Vector3(0f, 0.6f, 0f));

        // camera
        var cam = Camera.main;
        if (cam != null && cam.GetComponent<OrbitCamera>() == null) cam.gameObject.AddComponent<OrbitCamera>();
    }

    void BuildUnit(int s, Material steel, Material dark, Material copper, Color orange)
    {
        float len = 1.4f * s, y = 0.38f;
        AxleCyl("Motor Stator", transform, P(len, y, 0.22f), 0.4f, 0.46f, steel);
        AxleCyl("Windings A", transform, P(len, y, 0.5f), 0.42f, 0.05f, copper);
        AxleCyl("Windings B", transform, P(len, y, 0.57f), 0.42f, 0.05f, copper);
        AxleCyl("End Cap", transform, P(len, y, 0.64f), 0.44f, 0.08f, dark);
        AxleCyl("Reduction Gear", transform, P(len, y, -0.14f), 0.54f, 0.28f, steel);
        AxleCyl("Differential", transform, P(len, y, -0.38f), 0.4f, 0.22f, steel);
        AxleCyl("Drive Shaft", transform, P(len, 0.36f, 0), 0.06f, 1.55f, dark);

        foreach (int side in new[] { 1, -1 })
        {
            BuildWheel(len * 1.03f, 0.8f * side, side);
            // coil spring as a helix line
            var pts = new Vector3[121];
            for (int i = 0; i <= 120; i++)
            {
                float a = i / 120f * Mathf.PI * 12f;
                pts[i] = P(len * 1.03f + Mathf.Sin(a) * 0.06f, 0.55f + i / 120f * 0.45f, 0.64f * side + Mathf.Cos(a) * 0.06f);
            }
            Line("Spring", pts, 0.025f, new Color(0.13f, 0.13f, 0.13f));
            Prim(PrimitiveType.Cylinder, "Damper", transform, P(len * 1.03f, 0.75f, 0.64f * side), new Vector3(0.06f, 0.33f, 0.06f), dark);
        }

        // inverter with cooling fins
        Box("Inverter", transform, P(len - 0.05f * s, 0.7f, 0.2f), new Vector3(0.34f, 0.34f, 0.26f), Mat(new Color(0.63f, 0.66f, 0.69f), 0.8f, 0.6f));
        for (int i = 0; i < 5; i++) Box("Fin", transform, P(len - 0.05f * s, 0.88f, 0.06f + i * 0.07f), new Vector3(0.3f, 0.02f, 0.26f), steel);

        // high-voltage cables
        Cable(new[] { P(1.05f * s, 0.52f, 0.3f), P(1.2f * s, 0.6f, 0.35f), P(1.3f * s, 0.72f, 0.3f), P(1.3f * s, 0.84f, 0.2f) }, orange);
        Cable(new[] { P(1.3f * s, 0.86f, 0.15f), P(1.45f * s, 0.74f, 0.15f), P(1.5f * s, 0.6f, 0.2f), P(1.5f * s, 0.5f, 0.45f) }, orange);
        Cable(new[] { P(1.05f * s, 0.5f, -0.3f), P(1.25f * s, 0.55f, -0.35f), P(1.4f * s, 0.5f, -0.3f), P(1.45f * s, 0.45f, -0.2f) }, orange);
    }

    void BuildWheel(float len, float wid, int side)
    {
        var pivot = new GameObject("Wheel").transform;
        pivot.SetParent(transform, false); pivot.localPosition = P(len, 0.36f, wid);
        var tire = Mat(new Color(0.07f, 0.07f, 0.07f), 0f, 0.15f);
        var rim = Mat(new Color(0.85f, 0.87f, 0.88f), 0.9f, 0.8f);
        AxleCyl("Tire", pivot, Vector3.zero, 0.72f, 0.2f, tire);
        AxleCyl("Rim Disc", pivot, new Vector3(0.1f * side, 0, 0), 0.5f, 0.02f, Mat(new Color(0.09f, 0.1f, 0.11f), 0.5f, 0.5f));
        AxleCyl("Brake Disc", pivot, Vector3.zero, 0.34f, 0.03f, Mat(new Color(0.6f, 0.62f, 0.65f), 0.8f, 0.6f));
        for (int i = 0; i < 10; i++)
        {
            var sp = Prim(PrimitiveType.Cube, "Spoke", pivot, Vector3.zero, new Vector3(0.025f, 0.045f, 0.24f), rim);
            // spokes sit in the YZ plane, rotated around the X axle
            sp.transform.localRotation = Quaternion.Euler(i * 36f, 0, 0) * Quaternion.Euler(0, 0, 0);
            sp.transform.localPosition = Quaternion.Euler(i * 36f, 0, 0) * new Vector3(0.105f * side, 0, 0.13f);
        }
        wheels.Add(pivot);
    }

    // ---------- labels ----------
    void Label(string text, Vector3 anchor, Vector3 offset)
    {
        labels.Add(new Lbl { text = text, anchor = anchor, offset = offset });
    }

    void DrawLine(Vector2 a, Vector2 b)
    {
        Matrix4x4 m = GUI.matrix;
        float ang = Mathf.Atan2(b.y - a.y, b.x - a.x) * Mathf.Rad2Deg;
        GUIUtility.RotateAroundPivot(ang, a);
        GUI.DrawTexture(new Rect(a.x, a.y - 0.5f, (b - a).magnitude, 1f), px);
        GUI.matrix = m;
    }

    void DrawLabels()
    {
        var cam = Camera.main;
        if (cam == null || Event.current.type != EventType.Repaint) return;
        if (px == null) { px = new Texture2D(1, 1); px.SetPixel(0, 0, Color.white); px.Apply(); }
        if (lblStyle == null)
        {
            lblStyle = new GUIStyle(GUI.skin.label) { fontSize = 12, alignment = TextAnchor.MiddleCenter, wordWrap = false };
            lblStyle.padding = new RectOffset(6, 6, 2, 2);
            lblStyle.normal.textColor = new Color(0.05f, 0.1f, 0.2f);
        }
        float ppp = GUIUtility.pixelsPerPoint;
        Color old = GUI.color;
        foreach (var l in labels)
        {
            Vector3 sa = cam.WorldToScreenPoint(transform.TransformPoint(l.anchor));
            Vector3 sb = cam.WorldToScreenPoint(transform.TransformPoint(l.anchor + l.offset));
            if (sa.z < 0 || sb.z < 0) continue;
            Vector2 pa = new Vector2(sa.x, Screen.height - sa.y) / ppp, pb = new Vector2(sb.x, Screen.height - sb.y) / ppp;
            Vector2 size = lblStyle.CalcSize(new GUIContent(l.text));
            var r = new Rect(pb.x - size.x / 2f, pb.y - size.y / 2f, size.x, size.y);
            GUI.color = new Color(0.45f, 0.8f, 1f, 0.95f); DrawLine(pa, pb);
            GUI.color = new Color(1f, 1f, 1f, 0.9f); GUI.DrawTexture(r, px);
            GUI.color = Color.white; GUI.Label(r, l.text, lblStyle);
        }
        GUI.color = old;
    }

    // ---------- runtime ----------
    void Update()
    {
        foreach (var w in wheels) w.Rotate(Vector3.right, (charging ? 0f : throttle) * (regen ? 0.5f : 1f) * 540f * Time.deltaTime, Space.Self);

        float speed = (0.15f + throttle * 0.8f) * (regen ? -1f : 1f);
        ballMat.color = regen ? new Color(1f, 0.31f, 0.85f) : new Color(1f, 0.89f, 0.42f);
        foreach (var f in flows)
            for (int i = 0; i < f.balls.Length; i++)
            {
                bool vis = f.charge == charging;
                f.balls[i].gameObject.SetActive(vis);
                if (!vis) continue;
                f.t[i] = Mathf.Repeat(f.t[i] + (f.charge ? 0.35f : speed) * Time.deltaTime, 1f);
                float d = f.t[i] * f.len; int k = 1;
                while (k < f.cum.Length - 1 && f.cum[k] < d) k++;
                float seg = Mathf.Max(f.cum[k] - f.cum[k - 1], 1e-5f);
                f.balls[i].localPosition = Vector3.Lerp(f.pts[k - 1], f.pts[k], (d - f.cum[k - 1]) / seg);
            }
    }

    void OnGUI()
    {
        GUILayout.BeginArea(new Rect(12, 12, 240, 235), GUI.skin.box);
        GUILayout.Label("Polestar 4 powertrain");
        GUILayout.Label("Throttle " + Mathf.RoundToInt(throttle * 100) + "%");
        throttle = GUILayout.HorizontalSlider(throttle, 0, 1);
        regen = GUILayout.Toggle(regen, " Regen (energy flows back)");
        charging = GUILayout.Toggle(charging, " Charging from station");
        if (body != null) body.SetActive(GUILayout.Toggle(body.activeSelf, " Car body"));
        if (lid != null) lid.SetActive(GUILayout.Toggle(lid.activeSelf, " Battery lid"));
        GUILayout.EndArea();
        DrawLabels();
    }
}

public class Billboard : MonoBehaviour
{
    void LateUpdate() { if (Camera.main) transform.rotation = Camera.main.transform.rotation; }
}

// Left-drag to orbit, scroll to zoom. Uses the legacy Input Manager.
public class OrbitCamera : MonoBehaviour
{
    public Vector3 target = new Vector3(0, 0.5f, 0);
    float yaw = 130f, pitch = 28f, dist = 10f;
    void LateUpdate()
    {
        if (Input.GetMouseButton(0)) { yaw += Input.GetAxis("Mouse X") * 4f; pitch = Mathf.Clamp(pitch - Input.GetAxis("Mouse Y") * 4f, 2f, 85f); }
        dist = Mathf.Clamp(dist - Input.mouseScrollDelta.y * 0.5f, 3f, 16f);
        var rot = Quaternion.Euler(pitch, yaw, 0);
        transform.position = target + rot * new Vector3(0, 0, -dist);
        transform.LookAt(target);
    }
}
