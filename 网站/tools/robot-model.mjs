import {
  AmbientLight, BoxGeometry, CylinderGeometry, DirectionalLight,
  GridHelper, Group, Mesh, MeshStandardMaterial, PerspectiveCamera,
  Scene, SphereGeometry, Vector3, WebGLRenderer,
} from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const widget = document.querySelector("[data-model]");
if (widget) {
  const view = widget.querySelector("[data-model-viewport]");
  const message = widget.querySelector("[data-model-message]");
  const photo = view.querySelector("img");
  const parts = {
    vision: ["视觉感知", "头部摄像头获取场地图像，为足球、球门和场上机器人提供定位线索。"],
    control: ["运动控制", "控制单元把行走与射门指令转换成关节动作，并读取姿态反馈。"],
    hardware: ["供电与信号", "控制舱中的电源和接口为传感器、计算单元与驱动提供连接。"],
    mechanical: ["关节与结构", "髋、膝和踝关节形成腿部运动链，脚掌提供落脚支撑。"],
  };

  function createModel() {
    let renderer;
    try {
      renderer = new WebGLRenderer({ antialias: true, alpha: true });
    } catch {
      message.textContent = "机器人实拍 · 当前环境无法显示交互模型";
      return;
    }

    const scene = new Scene();
    const camera = new PerspectiveCamera(35, 1, 0.1, 36);
    const initial = new Vector3(2.8, 2.25, 5.1);
    camera.position.copy(initial);
    photo.hidden = true;
    view.prepend(renderer.domElement);
    renderer.domElement.setAttribute("aria-hidden", "true");
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
    renderer.setClearColor(0x141020, 0);

    const orbit = new OrbitControls(camera, renderer.domElement);
    orbit.target.set(0, 1.13, 0);
    orbit.enablePan = false;
    orbit.minDistance = 3.6;
    orbit.maxDistance = 9;
    orbit.maxPolarAngle = Math.PI * .57;
    orbit.update();
    const fill = new AmbientLight(0xdfc4ff, 1.85);
    const key = new DirectionalLight(0xfff3da, 3.4);
    const rim = new DirectionalLight(0xda84ff, 3.2);
    key.position.set(2, 5, 4);
    rim.position.set(-3, 3, -2);
    scene.add(fill, key, rim);
    const grid = new GridHelper(6, 24, 0x604271, 0x3f2e51);
    grid.position.y = -.019;
    scene.add(grid);

    const shell = new MeshStandardMaterial({ color: 0x665969, metalness: .48, roughness: .3 });
    const plate = new MeshStandardMaterial({ color: 0xb39ab5, metalness: .57, roughness: .28 });
    const dark = new MeshStandardMaterial({ color: 0x20192b, metalness: .27, roughness: .58 });
    const circuitry = new MeshStandardMaterial({ color: 0x796a49, metalness: .46, roughness: .45 });
    const light = new MeshStandardMaterial({ color: 0xeeff8b, emissive: 0x556220, roughness: .31 });
    const highlight = new MeshStandardMaterial({ color: 0xe5ff7d, emissive: 0x435115, metalness: .42, roughness: .32 });
    const groups = Object.fromEntries(Object.keys(parts).map(name => [name, new Group()]));
    scene.add(...Object.values(groups));
    const { vision, control, hardware, mechanical } = groups;

    function mesh(group, geometry, material, x, y, z) {
      const object = new Mesh(geometry, material);
      object.position.set(x, y, z);
      object.userData.base = material;
      group.add(object);
      return object;
    }
    function block(group, size, material, x, y, z) {
      return mesh(group, new BoxGeometry(...size), material, x, y, z);
    }
    function cylinder(group, radius, depth, material, x, y, z, axis = "z") {
      const object = mesh(group, new CylinderGeometry(radius, radius, depth, 20), material, x, y, z);
      if (axis === "z") object.rotation.x = Math.PI / 2;
      if (axis === "x") object.rotation.z = Math.PI / 2;
      return object;
    }

    block(mechanical, [.51,.30,.26], dark, 0, 1.36, 0);
    block(mechanical, [.43,.17,.23], shell, 0, 1.15, 0);
    block(mechanical, [.15,.10,.16], dark, 0, 1.89, 0);
    block(control, [.57,.31,.22], shell, 0, 1.65, .005);
    block(control, [.44,.24,.032], dark, 0, 1.68, .124);
    block(control, [.24,.13,.018], circuitry, 0, 1.69, .145);
    for (let i = -3; i <= 3; i++) block(control, [.012,.085,.012], plate, i * .029, 1.69, .157);

    block(hardware, [.37,.25,.20], shell, 0, 1.37, -.129);
    block(hardware, [.30,.16,.033], circuitry, 0, 1.38, -.241);
    for (let i = -2; i <= 2; i++) block(hardware, [.029,.11,.013], light, i * .055, 1.38, -.265);
    block(hardware, [.34,.08,.038], circuitry, 0, 1.39, .155);
    for (let i = -2; i <= 2; i++) block(hardware, [.030,.041,.008], plate, i * .055, 1.39, .179);

    const helmet = mesh(vision, new SphereGeometry(.218, 30, 20), shell, 0, 2.064, .005);
    helmet.scale.set(1,.79,.85);
    block(vision, [.30,.105,.068], dark, 0, 2.061, .170);
    for (const x of [-.065,.065]) {
      cylinder(vision,.046,.040,plate,x,2.06,.219);
      cylinder(vision,.031,.011,dark,x,2.06,.245);
      cylinder(vision,.014,.013,light,x,2.06,.252);
    }

    for (const side of [-1, 1]) {
      const arm = side * .384;
      const leg = side * .145;
      cylinder(mechanical, .103, .091, plate, side * .341, 1.72, 0, "x");
      block(mechanical, [.115,.23,.13], shell, arm, 1.56, 0);
      cylinder(mechanical, .066, .103, dark, arm, 1.418, .007, "x");
      block(mechanical, [.104,.18,.118], shell, arm, 1.311, .035);
      block(mechanical, [.096,.079,.121], dark, arm, 1.195, .048);
      cylinder(mechanical, .088, .128, plate, leg, 1.078, 0, "x");
      block(mechanical, [.155,.34,.21], shell, leg, .848, .018);
      block(mechanical, [.109,.241,.025], plate, leg, .86, .134);
      cylinder(mechanical, .092, .159, dark, leg, .621, .015, "x");
      cylinder(mechanical, .04, .169, plate, leg, .621, .015, "x");
      block(mechanical, [.145,.34,.172], shell, leg, .408, -.007);
      block(mechanical, [.10,.20,.020], dark, leg, .425, .09);
      cylinder(mechanical, .065, .13, plate, leg, .197, -.01, "x");
      block(mechanical, [.192,.115,.34], shell, leg, .093, .063);
      block(mechanical, [.194,.035,.348], dark, leg, .022, .064);
      for (const y of [.36,.43,.50]) block(mechanical, [.065,.008,.008], plate, leg, y, .105);
    }

    function render() {
      renderer.render(scene, camera);
    }
    function resize() {
      if (!view.clientWidth || !view.clientHeight) return;
      camera.aspect = view.clientWidth / view.clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(view.clientWidth, view.clientHeight, false);
      render();
    }
    new ResizeObserver(resize).observe(view);
    orbit.addEventListener("change", render);
    const buttons = [...widget.querySelectorAll("[data-part]")];
    function select(part) {
      for (const [name, group] of Object.entries(groups)) {
        group.children.forEach(item => {
          item.material = name === part && item.userData.base !== dark ? highlight : item.userData.base;
        });
      }
      buttons.forEach(button => button.setAttribute("aria-pressed", String(button.dataset.part === part)));
      widget.querySelector("[data-model-title]").textContent = parts[part][0];
      widget.querySelector("[data-model-copy]").textContent = parts[part][1];
      render();
    }
    buttons.forEach(button => button.addEventListener("click", () => select(button.dataset.part)));
    const explode = widget.querySelector("[data-explode]");
    explode.addEventListener("click", () => {
      const open = explode.getAttribute("aria-pressed") !== "true";
      explode.setAttribute("aria-pressed", String(open));
      vision.position.y = open ? .27 : 0;
      control.position.z = open ? .31 : 0;
      hardware.position.z = open ? -.37 : 0;
      render();
    });
    widget.querySelector("[data-model-reset]").addEventListener("click", () => {
      camera.position.copy(initial);
      orbit.target.set(0, 1.13, 0);
      orbit.update();
      render();
    });
    widget.querySelectorAll("[data-model-options]").forEach(element => { element.hidden = false; });
    message.textContent = "人形足球机器人 · 结构与装配示意";
    select("vision");
    resize();
  }

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      observer.disconnect();
      createModel();
    }, { rootMargin: "120px" });
    observer.observe(view);
  } else {
    createModel();
  }
}
