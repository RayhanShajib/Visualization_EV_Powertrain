
import json
import bpy
import math
from mathutils import Vector, Quaternion

STEP = 150
ZOOM = 1.0
GROW = 45
PREVIEW = True
DELETE_OLD_WIRES = True
RECOLOR = True
REMOVE_DUPLICATE_CAR = True
INCLUDE_COOLING = True

# Wheel animation
WHEEL_ROTATIONS = 1.5
WHEEL_SPIN_SPEED = 1.0
WHEEL_KEYFRAME_SEGMENTS = 12

# Wire appearance
WIRE_WHITE = (1.0, 1.0, 1.0, 1.0)
WIRE_ORANGE = (1.0, 0.22, 0.015, 1.0)
WIRE_COOLANT = (0.1, 0.8, 1.0, 1.0)
WIRE_REGEN = WIRE_ORANGE

WIRE_THICKNESS = 0.007
HEAVY_WIRE_THICKNESS = 0.010

NAMES = {
    "PORT": "Port_Flap__open_",
    "BATTERY": "Battery_Wire_Hole",
    "STATION": "Power_Station",
    "FINV": "Inverter",
    "RINV": "Inverter_1",
    "FMOTOR": "Motor_Stator",
    "RMOTOR": "Motor_Stator_1",
    "FGEAR": "Reduction_Gear",
    "RGEAR": "Reduction_Gear_1",
    "FDIFF": "Differential",
    "RDIFF": "Differential_1",
    "FWL": "Wheel",
    "FWR": "Wheel_1",
    "RWL": "Wheel_2",
    "RWR": "Wheel_3",
    "RADIATOR": "Radiator",
    "RESERVOIR": "Reservoir",
}

WHEELS = ("FWL", "FWR", "RWL", "RWR")

scene = bpy.context.scene

old = [
    "wire_", "info_", "box_", "label_", "mark_",
    "DiagramCam", "EV_WheelSpin_"
]

# ------------------------------------------------------------------
# RESTORE WHEEL PARENTING FROM A PREVIOUS RUN
# ------------------------------------------------------------------

for wheel_name in ("Wheel", "Wheel_1", "Wheel_2", "Wheel_3"):

    wheel = scene.objects.get(wheel_name)

    if wheel and wheel.parent and wheel.parent.name.startswith("EV_WheelSpin_"):

        pivot = wheel.parent
        original_parent = scene.objects.get(pivot.get("orig_parent", ""))
        world_matrix = wheel.matrix_world.copy()

        wheel.parent = original_parent
        wheel.matrix_world = world_matrix

if DELETE_OLD_WIRES:
    old.append("B\u00e9zierCurve")

for o in list(bpy.data.objects):
    if o.name.startswith(tuple(old)):
        bpy.data.objects.remove(o, do_unlink=True)

scene.frame_set(1)
bpy.context.view_layer.update()


def is_arrow(o):
    return o.name == "Pulse" or o.name.startswith("Pulse_")


# ------------------------------------------------------------------
# REMEMBER PULSE ARROW POSITIONS AND DELETE THE ARROWS
# ------------------------------------------------------------------

arrows = {
    o.name: list(o.matrix_world.translation)
    for o in scene.objects if is_arrow(o)
}

if arrows:
    scene["arrow_positions"] = json.dumps(arrows)

elif scene.get("arrow_positions"):
    arrows = json.loads(scene["arrow_positions"])

else:
    raise RuntimeError("No Pulse arrows found and no saved positions.")

for o in list(scene.objects):
    if is_arrow(o):
        bpy.data.objects.remove(o, do_unlink=True)


# ------------------------------------------------------------------
# DELETE THE TWIN CAR
# ------------------------------------------------------------------

def name_number(o):
    tail = o.name.rsplit("_", 1)[-1]
    return int(tail) if tail.isdigit() else -1


def remove_duplicate_car():

    groups = {}

    for o in scene.objects:

        if o.type != "MESH" or o.name == "EV_Charcoal_Floor":
            continue

        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]

        key = (
            tuple(round(min(p[i] for p in pts), 3) for i in range(3)),
            tuple(round(max(p[i] for p in pts), 3) for i in range(3)),
        )

        groups.setdefault(key, []).append(o)

    removed = 0

    for members in groups.values():

        if len(members) < 2:
            continue

        members.sort(key=name_number)

        for twin in members[1:]:
            bpy.data.objects.remove(twin, do_unlink=True)
            removed += 1

    print("Duplicate parts removed:", removed)


if REMOVE_DUPLICATE_CAR:
    remove_duplicate_car()


# ------------------------------------------------------------------
# RECOLOR
# ------------------------------------------------------------------

def lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexcol(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (lin(r), lin(g), lin(b), 1)


C_METAL = ("#A8B0B8", 0.7, 0.35)
C_DARK = ("#292E36", 0.0, 0.5)
C_BATTERY = ("#1F6EE0", 0.0, 0.3)
C_COPPER = ("#C27A3B", 0.7, 0.35)
C_INVERTER = ("#A1A8B0", 0.0, 0.5)
C_TIRE = ("#121212", 0.0, 0.8)
C_RIM = ("#D9DEE0", 0.7, 0.3)
C_RADIATOR = ("#14171C", 0.0, 0.6)
C_FINS = ("#A8B0B8", 0.5, 0.4)
C_CHASSIS = ("#A8B0B8", 0.5, 0.45)
C_BATTERY_LID = ("#B5BDC5", 0.5, 0.4)
C_COOLING = ("#99E0FF", 0.2, 0.4)


RECOLOR_EXACT = {
    "Inverter": C_INVERTER,
    "Inverter_1": C_INVERTER,
    "Motor_Stator": C_METAL,
    "Motor_Stator_1": C_METAL,
    "Reduction_Gear": C_METAL,
    "Reduction_Gear_1": C_METAL,
    "Differential": C_METAL,
    "Differential_1": C_METAL,
}

RECOLOR_WHEELS = ("Wheel", "Wheel_1", "Wheel_2", "Wheel_3")

RECOLOR_KEYWORDS = [
    (("radiator",), (), C_RADIATOR),
    (("cooling",), ("pipe", "hose"), C_RADIATOR),
    (("cooling_pipe",), (), C_COOLING),
    (("cooling_hose",), (), C_COOLING),
    (("fin",), ("final", "find", "finish"), C_FINS),
    (("cell",), (), C_BATTERY),
    (("battery_lid",), (), C_BATTERY_LID),
    (("chassis",), (), C_CHASSIS),
    (("base_plate",), (), C_CHASSIS),
    (("skateboard",), (), C_CHASSIS),
]

TIRE_WORDS = ("tire", "tyre", "rubber")
COPPER_WORDS = ("winding", "coil", "copper")

RECOLOR_SKIP = (
    "wire_", "info_", "box_", "label_", "mark_",
    "DiagramCam", "Pulse"
)


def recolor_model():

    cache = {}

    def make_mat(name, spec):

        key = (name, spec)

        if key in cache:
            return cache[key]

        hx, metallic, rough = spec
        col = hexcol(hx)

        mat = bpy.data.materials.new("car_" + name)
        mat.use_nodes = True
        mat.diffuse_color = col

        for n in mat.node_tree.nodes:

            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Base Color"].default_value = col
                n.inputs["Metallic"].default_value = metallic
                n.inputs["Roughness"].default_value = rough

        cache[key] = mat
        return mat

    def meshes_of(o):

        return [
            m for m in [o, *o.children_recursive]
            if m.type == "MESH"
        ]

    def paint_all(o, name, spec):

        for m in meshes_of(o):

            if m.name.startswith(RECOLOR_SKIP):
                continue

            low = m.name.lower()

            old_material_names = [
                slot.material.name.lower()
                for slot in m.material_slots
                if slot.material
            ]

            is_copper = any(
                word in low or any(
                    word in mat_name
                    for mat_name in old_material_names
                )
                for word in COPPER_WORDS
            )

            if is_copper:
                selected = C_COPPER
                mat_name = "copper"
            else:
                selected = spec
                mat_name = name

            m.data.materials.clear()
            m.data.materials.append(make_mat(mat_name, selected))

    def paint_wheel(o):

        for m in meshes_of(o):

            if m.name.startswith(RECOLOR_SKIP):
                continue

            low = m.name.lower()

            if not m.material_slots:
                m.data.materials.append(make_mat("rim", C_RIM))

            for slot in m.material_slots:

                old_name = (
                    slot.material.name.lower()
                    if slot.material else ""
                )

                is_tire = any(
                    word in old_name or word in low
                    for word in TIRE_WORDS
                )

                if is_tire:
                    slot.material = make_mat("tire", C_TIRE)
                else:
                    slot.material = make_mat("rim", C_RIM)

    for name, spec in RECOLOR_EXACT.items():

        o = scene.objects.get(name)

        if o:
            paint_all(o, name, spec)
        else:
            print("Not found:", name)

    for name in RECOLOR_WHEELS:

        o = scene.objects.get(name)

        if o:
            paint_wheel(o)
        else:
            print("Not found:", name)

    done = set(RECOLOR_EXACT) | set(RECOLOR_WHEELS)

    for o in scene.objects:

        if (
            o.type != "MESH"
            or o.name.startswith(RECOLOR_SKIP)
            or o.name in done
        ):
            continue

        p = o.parent
        skip = False

        while p:

            if p.name in done:
                skip = True
                break

            p = p.parent

        if skip:
            continue

        low = o.name.lower()

        for need, avoid, spec in RECOLOR_KEYWORDS:

            if (
                any(w in low for w in need)
                and not any(w in low for w in avoid)
            ):

                paint_all(o, need[0], spec)
                print("Painted:", o.name, "->", need[0])
                break

    print("Unity car-part colors applied.")


if RECOLOR:
    recolor_model()


# ------------------------------------------------------------------
# POWER FLOW VIDEO
# ------------------------------------------------------------------

def corners(o):

    return [
        m.matrix_world @ Vector(c)
        for m in [o, *o.children_recursive]
        if m.type == "MESH"
        for c in m.bound_box
    ]


def bounds(objs):

    p = [
        v for o in objs
        for v in (
            corners(o)
            or [o.matrix_world.translation.copy()]
        )
    ]

    lo = Vector([min(v[i] for v in p) for i in range(3)])
    hi = Vector([max(v[i] for v in p) for i in range(3)])

    return lo, hi


def top_of(o):

    lo, hi = bounds([o])

    return Vector((
        (lo.x + hi.x) / 2,
        (lo.y + hi.y) / 2,
        hi.z
    ))


def centre_of(o):

    lo, hi = bounds([o])
    return (lo + hi) / 2


def named(word):

    return [
        o for o in scene.objects
        if word in o.name.lower()
    ]


real = {k: scene.objects[v] for k, v in NAMES.items()}

pos = {k: top_of(o) for k, o in real.items()}

for k in WHEELS:
    pos[k] = centre_of(real[k])


def pt(token):

    if token.startswith("Pulse"):
        return Vector(arrows[token])

    return pos[token]


rm, fm = pos["RMOTOR"], pos["FMOTOR"]
L = (fm - rm).length
Z = Vector((0, 0, 1))


# ------------------------------------------------------------------
# CHARCOAL GREY BACKGROUND + SUBTLE FLOOR
# ------------------------------------------------------------------

charcoal_color = hexcol("#24272D")

if scene.world is None:
    scene.world = bpy.data.worlds.new("EV_Charcoal_World")

world = scene.world
world.use_nodes = True

background = world.node_tree.nodes.get("Background")

if background:
    background.inputs["Color"].default_value = charcoal_color
    background.inputs["Strength"].default_value = 0.6


model_objects = [
    o for o in scene.objects
    if o.type == "MESH"
    and o.name != "EV_Charcoal_Floor"
]

if model_objects:

    all_corners = []

    for obj in model_objects:
        for corner in obj.bound_box:
            all_corners.append(obj.matrix_world @ Vector(corner))

    min_x = min(v.x for v in all_corners)
    max_x = max(v.x for v in all_corners)
    min_y = min(v.y for v in all_corners)
    max_y = max(v.y for v in all_corners)
    min_z = min(v.z for v in all_corners)

    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2

    model_width = max(max_x - min_x, 1.0)
    model_depth = max(max_y - min_y, 1.0)

    floor_size = max(model_width, model_depth) * 2.5
    floor_z = min_z - max(L * 0.015, 0.02)

    old_floor = bpy.data.objects.get("EV_Charcoal_Floor")

    if old_floor:
        bpy.data.objects.remove(old_floor, do_unlink=True)

    bpy.ops.mesh.primitive_plane_add(
        size=1,
        location=(center_x, center_y, floor_z)
    )

    floor = bpy.context.object
    floor.name = "EV_Charcoal_Floor"
    floor.scale = (floor_size, floor_size, 1)

    floor_mat = bpy.data.materials.get("EV_Charcoal_Floor_Material")

    if floor_mat is None:
        floor_mat = bpy.data.materials.new("EV_Charcoal_Floor_Material")

    floor_mat.use_nodes = True
    floor_color = hexcol("#353B44")
    floor_mat.diffuse_color = floor_color

    principled = floor_mat.node_tree.nodes.get("Principled BSDF")

    if principled:
        principled.inputs["Base Color"].default_value = floor_color
        principled.inputs["Roughness"].default_value = 0.72
        principled.inputs["Metallic"].default_value = 0.05

    floor.data.materials.clear()
    floor.data.materials.append(floor_mat)

    print("Charcoal grey background and subtle floor added.")

else:
    print("No model mesh objects found. Floor was not created.")


# ------------------------------------------------------------------
# REMOVE CAR AND COMPONENT SHADOWS
# ------------------------------------------------------------------

for obj in model_objects:

    if hasattr(obj, "visible_shadow"):
        obj.visible_shadow = False

for obj in scene.objects:

    if obj.type == "LIGHT":

        if hasattr(obj.data, "use_shadow"):
            obj.data.use_shadow = False

print("Car-part and light shadows disabled.")


# ------------------------------------------------------------------
# AUTOMATIC WHEEL PIVOTS
# ------------------------------------------------------------------

wheel_spin_objects = {}

wheel_rotation_totals = {name: 0.0 for name in WHEELS}


def get_wheel_axis(wheel):

    points = corners(wheel)

    if not points:
        raise RuntimeError(
            "Cannot calculate wheel dimensions: " + wheel.name
        )

    dimensions = [
        max(p[i] for p in points) - min(p[i] for p in points)
        for i in range(3)
    ]

    axle_index = dimensions.index(min(dimensions))

    axis = Vector((
        1 if axle_index == 0 else 0,
        1 if axle_index == 1 else 0,
        1 if axle_index == 2 else 0
    ))

    return axis.normalized()


def create_wheel_pivot(key):

    wheel = real[key]

    lo, hi = bounds([wheel])
    centre = (lo + hi) / 2

    axis = get_wheel_axis(wheel)

    original_parent = wheel.parent
    original_world = wheel.matrix_world.copy()

    empty = bpy.data.objects.new("EV_WheelSpin_" + wheel.name, None)
    scene.collection.objects.link(empty)

    empty.empty_display_type = "PLAIN_AXES"
    empty.empty_display_size = L * 0.025
    empty.location = centre
    empty.rotation_mode = "QUATERNION"
    empty["orig_parent"] = original_parent.name if original_parent else ""

    bpy.context.view_layer.update()

    wheel.parent = empty
    wheel.matrix_world = original_world

    wheel_spin_objects[key] = {"empty": empty, "axis": axis}

    print(
        "Wheel pivot created:",
        wheel.name,
        "Axis:",
        tuple(round(v, 3) for v in axis)
    )


for key in WHEELS:
    create_wheel_pivot(key)


# ------------------------------------------------------------------
# BLENDER ACTION API COMPATIBILITY
# ------------------------------------------------------------------

def set_linear_interpolation(obj):

    if not obj.animation_data:
        return

    action = obj.animation_data.action

    if not action:
        return

    if hasattr(action, "fcurves"):

        for fcurve in action.fcurves:

            for keyframe in fcurve.keyframe_points:
                keyframe.interpolation = "LINEAR"

        return

    if hasattr(action, "layers"):

        slot = getattr(obj.animation_data, "action_slot", None)

        if slot is None:
            print("Warning: Animation Action Slot not found.")
            return

        for layer in action.layers:

            for strip in layer.strips:

                if not hasattr(strip, "channelbag"):
                    continue

                try:
                    bag = strip.channelbag(slot, ensure=False)
                except TypeError:
                    try:
                        bag = strip.channelbag(slot)
                    except Exception:
                        bag = None
                except Exception:
                    bag = None

                if bag:

                    for fcurve in bag.fcurves:

                        for keyframe in fcurve.keyframe_points:
                            keyframe.interpolation = "LINEAR"


# ------------------------------------------------------------------
# CONTINUOUS WHEEL ROTATION
# ------------------------------------------------------------------

def animate_wheels_continuously(wheel_keys, start_frame, end_frame, direction):

    duration = max(end_frame - start_frame, 1)

    rotations = (duration / STEP) * WHEEL_ROTATIONS * WHEEL_SPIN_SPEED

    rotation_amount = rotations * 2 * math.pi * direction

    segments = max(
        math.ceil((duration / STEP) * WHEEL_KEYFRAME_SEGMENTS),
        1
    )

    for key in wheel_keys:

        if key not in wheel_spin_objects:
            continue

        data = wheel_spin_objects[key]
        empty = data["empty"]
        axis = data["axis"]

        start_angle = wheel_rotation_totals[key]

        for i in range(segments + 1):

            fraction = i / segments

            current_angle = start_angle + rotation_amount * fraction
            current_frame = start_frame + duration * fraction

            empty.rotation_quaternion = Quaternion(axis, current_angle)

            empty.keyframe_insert(
                data_path="rotation_quaternion",
                frame=current_frame
            )

        set_linear_interpolation(empty)

        wheel_rotation_totals[key] = start_angle + rotation_amount

    print(
        "Continuous wheel rotation:", wheel_keys,
        "Direction:", direction,
        "From:", start_frame, "To:", end_frame,
        "Rotations:", round(rotations, 2)
    )


# ------------------------------------------------------------------
# CAMERA DIRECTION
# ------------------------------------------------------------------

fwd = Vector((fm.x - rm.x, fm.y - rm.y, 0)).normalized()

out = fwd.cross(Z)

if (pos["PORT"] - pos["BATTERY"]).dot(out) < 0:
    out = -out


def glow(color):

    mat = bpy.data.materials.new("glow")
    mat.use_nodes = True
    mat.diffuse_color = color

    for node in mat.node_tree.nodes:

        if node.type == "BSDF_PRINCIPLED":

            node.inputs["Base Color"].default_value = (0, 0, 0, 1)
            node.inputs["Emission Color"].default_value = color
            node.inputs["Emission Strength"].default_value = 4

    return mat


def add(name, data, start=None, stop=None):

    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)

    if start:

        keys = [(1, start > 1), (start, False)]

        if stop:
            keys.append((stop, True))

        for frame, hidden in keys:

            obj.hide_render = obj.hide_viewport = hidden

            obj.keyframe_insert("hide_render", frame=frame)
            obj.keyframe_insert("hide_viewport", frame=frame)

    return obj


def box_mesh(lo, hi, color):

    mesh = bpy.data.meshes.new("cube")

    v = [
        (x, y, z)
        for x in (lo.x, hi.x)
        for y in (lo.y, hi.y)
        for z in (lo.z, hi.z)
    ]

    f = [
        (0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
        (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)
    ]

    mesh.from_pydata(v, [], f)
    mesh.update()
    mesh.materials.append(glow(color))

    return mesh


# ------------------------------------------------------------------
# CABLE FUNCTION
# ------------------------------------------------------------------

def cable(route, start, opts):

    pts = [pt(t) for t in route]

    if opts.get("offset"):
        shift = out * L * 0.014 + Z * L * 0.010
        pts = [p + shift for p in pts]

    if len(pts) == 2:

        a, b = pts

        top = (a + b) / 2
        top.z = max(a.z, b.z) + min((b - a).length * 0.12, L * 0.1)

        pts = [a, top, b]

    if opts.get("color"):
        wire_color = opts["color"]
        wire_label = "special wire"
    elif route[-1] == "PORT":
        wire_color = WIRE_WHITE
        wire_label = "WHITE station-to-port wire"
    else:
        wire_color = WIRE_ORANGE
        wire_label = "ORANGE power wire"

    heavy = opts.get("heavy", False)

    curve = bpy.data.curves.new("wire_", "CURVE")

    curve.dimensions = "3D"

    curve.bevel_depth = (
        L * HEAVY_WIRE_THICKNESS if heavy else L * WIRE_THICKNESS
    )

    curve.bevel_resolution = 4
    curve.resolution_u = 24
    curve.use_fill_caps = True
    curve.bevel_factor_mapping_end = "SPLINE"

    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(pts) - 1)

    for point, p in zip(spline.bezier_points, pts):

        point.co = p
        point.handle_left_type = "AUTO"
        point.handle_right_type = "AUTO"

    curve.materials.append(glow(wire_color))

    for frame, value in ((start, 0), (start + GROW, 1)):

        curve.bevel_factor_end = value
        curve.keyframe_insert("bevel_factor_end", frame=frame)

    add("wire_", curve, start)

    print(wire_label, "Thickness:", curve.bevel_depth)


# ------------------------------------------------------------------
# CAMERA
# ------------------------------------------------------------------

cam_data = bpy.data.cameras.new("DiagramCam")
cam = add("DiagramCam", cam_data)

view = (out * 0.7 + Z * 0.9).normalized()

cam.rotation_euler = view.to_track_quat("Z", "Y").to_euler()

cam_data.clip_start = L * 0.005
cam_data.clip_end = L * 100

scene.camera = cam

screen = cam_data.view_frame(scene=scene)

tan_x = max(abs(c.x) for c in screen) / -screen[0].z
tan_y = max(abs(c.y) for c in screen) / -screen[0].z


def shot(target, radius, frame):

    cam.location = target + view * (radius / tan_y) * ZOOM
    cam.keyframe_insert("location", frame=frame)


def info(words, start, stop, top=None):

    lines = [ln for ln in words.split("\n") if ln.strip()]
    n = len(lines)
    longest = max(len(ln) for ln in lines)

    scale = 0.11 if (n <= 4 and longest <= 40) else 0.085

    if top is None:
        top = min(-0.88 + (n - 1) * scale * 1.2, -0.3)

    d = cam_data.clip_start * 3

    text = bpy.data.curves.new("info_", "FONT")
    text.body = "\n".join(lines)
    text.size = tan_y * d * scale

    text.materials.append(glow((1, 1, 1, 1)))

    obj = add("info_", text, start, stop)
    obj.parent = cam
    obj.location = (-tan_x * d * 0.93, tan_y * d * top, -d)


def overview(points, frame):

    centre = sum(points, Vector()) / len(points)

    radius = max((p - centre).length for p in points) * 0.8 + L * 0.18

    shot(centre, radius, frame)


def area(spec):

    kind, val = spec

    if kind == "battery" and named("battery_lid"):
        return bounds(named("battery_lid"))

    if kind == "obj":
        return bounds([real[k] for k in val])

    h = Vector((L, L, L)) * 0.05
    p = pt(val)

    return p - h, p + h


# ------------------------------------------------------------------
# HIGHLIGHT COLOURS
# ------------------------------------------------------------------

GREEN, PINK, BLUE = (
    (0.1, 1, 0.2, 1),
    (1, 0.05, 0.6, 1),
    (0.15, 0.25, 1, 1)
)

YELLOW, WHITE = (
    (1, 0.75, 0.05, 1),
    (1, 1, 1, 1)
)

CYAN = (0.1, 0.8, 1, 1)

MOTOR = (
    " (PMSM)\n"
    "Three-Phase AC Supply\n"
    "Motor Torque: 343 Nm\n"
    "Electrical to Mechanical Energy\n"
)

GEAR = (
    "Reduction Gear\n"
    "Motor Torque: 343 Nm\n"
    "Gear Ratio: 13.8:1\n"
    "Output Torque: 343 Nm x 13.8 = about 4730 Nm"
)


# ------------------------------------------------------------------
# ROUTES THROUGH THE MODEL ARROWS
# ------------------------------------------------------------------

SPINE = ["Pulse_35", "Pulse_31", "Pulse_32", "Pulse_33", "Pulse_34"]

FRONT = ["Pulse_1", "Pulse_3", "Pulse_5"]

REAR = ["Pulse_7", "Pulse_9", "Pulse_11"]


# ------------------------------------------------------------------
# POWER FLOW STEPS
# ------------------------------------------------------------------

STEPS = [

    # CHARGING ------------------------------------------------------

    (
        [["Pulse_24", "Pulse_23", "Pulse_27",
          "Pulse_28", "Pulse_25", "Pulse_26", "PORT"]],
        GREEN,
        ("obj", ["PORT"]),
        "DC FAST CHARGING\n"
        "Power: 200 kW\n"
        "Battery Voltage: 407 V\n"
        "Estimated Current: 491 A\n",
        {"id": "station_port"}
    ),

    (
        [["PORT", "Pulse_21", "Pulse_22", "Pulse_20",
          "Pulse_30", "Pulse_29", "BATTERY"]],
        PINK,
        ("battery", None),
        "Direct DC Battery Charging\n"
        "Battery Pack: 100 kWh\n"
        "Nominal 407 V\n"
        "Battery Usable 94%, Reserve 6%\n"
        "Total Cells: 110, Each Cell: Approx. 3.7 V\n",
        {"id": "port_battery"}
    ),

    # REAR DRIVE FIRST ---------------------------------------------

    (
        [["BATTERY", "Pulse_35"] + REAR + ["RINV"]],
        PINK,
        ("obj", ["RINV"]),
        "REAR TRACTION INVERTER\n"
        "Input: High-Voltage DC\n"
        "Output: 3-Phase AC\n"
        "Six Power Switches\n"
        "Controls Motor Speed and Torque",
        {"id": "rear_inv"}
    ),

    (
        [["RINV", "RMOTOR"]],
        BLUE,
        ("obj", ["RMOTOR"]),
        "Rear Motor" + MOTOR,
        {"id": "rear_motor"}
    ),

    (
        [["RMOTOR", "RGEAR"]],
        WHITE,
        ("obj", ["RGEAR"]),
        GEAR,
        {"id": "rear_gear"}
    ),

    (
        [["RGEAR", "RDIFF"]],
        WHITE,
        ("obj", ["RDIFF"]),
        "REAR Differential\n"
        "Transfers torque to both rear wheels.\n"
        "Allows different wheel speeds in corners.\n"
        "Supports smooth turning.\n"
        "Reduces tyre scrubbing and drivetrain stress.\n",
        {"id": "rear_diff"}
    ),

    (
        [["RDIFF", "RWL"], ["RDIFF", "RWR"]],
        WHITE,
        ("obj", ["RWL", "RWR"]),
        "Rear Wheels\nHalf shaft (CV joint)\nThe car moves",
        {"id": "rear_wheels"}
    ),

    # FRONT DRIVE SECOND -------------------------------------------

    (
        [["BATTERY"] + SPINE + FRONT + ["FINV"]],
        PINK,
        ("obj", ["FINV"]),
        "FRONT TRACTION INVERTER\n"
        "Input: High-Voltage DC\n"
        "Output: Three-Phase AC\n"
        "Six Power Switches\n"
        "Controls Motor Speed and Torque\n"
        "Supports Regenerative Braking\n",
        {"id": "front_inv"}
    ),

    (
        [["FINV", "FMOTOR"]],
        BLUE,
        ("obj", ["FMOTOR"]),
        "Front Motor" + MOTOR,
        {"id": "front_motor"}
    ),

    (
        [["FMOTOR", "FGEAR"]],
        WHITE,
        ("obj", ["FGEAR"]),
        GEAR,
        {"id": "front_gear"}
    ),

    (
        [["FGEAR", "FDIFF"]],
        WHITE,
        ("obj", ["FDIFF"]),
        "Front Differential\n"
        "Transfers torque to both front wheels.\n"
        "Allows different wheel speeds in corners.\n"
        "Supports smooth vehicle turning.\n"
        "Reduces tyre scrubbing.\n",
        {"id": "front_diff"}
    ),

    (
        [["FDIFF", "FWL"], ["FDIFF", "FWR"]],
        WHITE,
        ("obj", ["FWL", "FWR"]),
        "Front Wheels\nHalf shaft (CV joint)\nThe car moves",
        {"id": "front_wheels"}
    ),
]


# ------------------------------------------------------------------
# UPDATED COOLING SYSTEM
#
# Route 1:
# Radiator -> Reservoir -> Front inverter -> Front motor
#
# Route 2:
# Front inverter -> Front arrows -> Spine arrows -> Battery
#
# Only this cooling section has been updated.
# ------------------------------------------------------------------

if INCLUDE_COOLING:

    cooling_routes = [

        [
            "RADIATOR",
            "RESERVOIR",
            "FINV",
            "FMOTOR"
        ],

        [
            "FINV"
        ] + FRONT[::-1] + SPINE[::-1] + [
            "BATTERY"
        ],

    ]

    STEPS.append((
        cooling_routes,
        CYAN,
        ("obj", ["RADIATOR"]),

        "Cooling System\n"
        "Radiator, pumps and fans\n"
        "Coolant flows through the reservoir\n"
        "Front inverter and front motor\n"
        "Continues towards the battery",

        {
            "id": "cooling",
            "color": WIRE_COOLANT,
            "offset": True
        }
    ))


# ------------------------------------------------------------------
# REGENERATIVE BRAKING: FRONT AND REAR AXLE TOGETHER
# ------------------------------------------------------------------

STEPS += [

    (
        [
            ["FWL", "FDIFF", "FGEAR", "FMOTOR"],
            ["FWR", "FDIFF"],
            ["RWL", "RDIFF", "RGEAR", "RMOTOR"],
            ["RWR", "RDIFF"],
        ],
        YELLOW,
        ("obj", ["FMOTOR", "RMOTOR"]),
        "Regenerative Braking\n"
        "Wheels drive the motors during deceleration.\n"
        "Motors act as generators.\n"
        "Inverters convert generated AC into DC.\n"
        "Battery receives recovered energy.\n",
        {"id": "regen_1", "heavy": True, "color": WIRE_REGEN}
    ),

    (
        [
            ["FMOTOR", "FINV"] + FRONT[::-1] + SPINE[::-1] + ["BATTERY"],
            ["RMOTOR", "RINV"] + REAR[::-1] + ["Pulse_35", "BATTERY"],
        ],
        YELLOW,
        ("battery", None),
        "Regenerative Energy\n"
        "Sent back to the battery\n"
        "The battery recharges",
        {"id": "regen_2", "heavy": True, "color": WIRE_REGEN}
    ),
]


# ------------------------------------------------------------------
# BUILD ANIMATION
# ------------------------------------------------------------------

frame = 1
step_start = {}

overview(
    [pos["STATION"], pos["PORT"], pos["FMOTOR"], pos["RMOTOR"]],
    1
)

for routes, color, focus, words, opts in STEPS:

    step_start[opts["id"]] = frame

    points = [pt(t) for r in routes for t in r]

    overview(points, frame + 25)

    for r in routes:
        cable(r, frame + 25, opts)

    overview(points, frame + 25 + GROW)

    lo, hi = area(focus)
    centre = (lo + hi) / 2

    radius = max((hi - lo).length * 0.8, L * 0.13)

    shot(centre, radius, frame + 95)
    shot(centre, radius * 0.93, frame + STEP)

    pad = Vector((L, L, L)) * 0.008

    mark = add(
        "mark_",
        box_mesh(lo - pad, hi + pad, color),
        frame + 85,
        frame + STEP
    )

    edges = mark.modifiers.new("edges", "WIREFRAME")
    edges.thickness = L * 0.004

    info(words, frame + 85, frame + STEP)

    frame += STEP


# ------------------------------------------------------------------
# CONTINUOUS WHEEL ROTATION TIMING
# ------------------------------------------------------------------

rear_start = step_start["rear_wheels"] + 25 + GROW
front_start = step_start["front_wheels"] + 25 + GROW
regen_start = step_start["regen_1"] + 25 + GROW
regen_end = frame

print("----------------------------------")
print("Rear wheels start:", rear_start)
print("Front wheels start:", front_start)
print("Regenerative braking starts:", regen_start)
print("Regenerative rotation ends:", regen_end)
print("----------------------------------")

animate_wheels_continuously(["RWL", "RWR"], rear_start, regen_start, direction=1)
animate_wheels_continuously(["FWL", "FWR"], front_start, regen_start, direction=1)
animate_wheels_continuously(
    ["FWL", "FWR", "RWL", "RWR"], regen_start, regen_end, direction=-1
)


# ------------------------------------------------------------------
# FINAL PICTURE
# ------------------------------------------------------------------

overview(
    [pos["STATION"], pos["PORT"], pos["FMOTOR"], pos["RMOTOR"]],
    frame + 45
)

info(
    "Also in the system:\n"
    "DC fast charging: max about 200 kW\n"
    "DC-DC converter: 400 V to 12 V\n"
    "Control system: sensors, torque and regen",
    frame + 30,
    frame + 160,
    top=-0.35
)


# ------------------------------------------------------------------
# RENDER SETTINGS
# ------------------------------------------------------------------

scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = frame + 160

scene.render.resolution_percentage = 50 if PREVIEW else 100

scene.frame_set(1)

for a in bpy.context.screen.areas if bpy.context.screen else []:

    if a.type == "VIEW_3D":
        a.spaces.active.region_3d.view_perspective = "CAMERA"


print("----------------------------------")
print("EV POWER FLOW ANIMATION COMPLETE")
print("Station-to-port wire is WHITE, power wires are ORANGE.")
print("Coolant wire is CYAN (radiator, reservoir, front inverter, front motor, battery).")
print("Braking energy returns from front and rear axle to the battery.")
print("Rear drive first, front drive second.")
print("Total seconds:", scene.frame_end // 30)
print("----------------------------------")
