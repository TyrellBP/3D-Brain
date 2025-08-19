from flask import Flask, render_template_string
import json

app = Flask(__name__)

# Anatomical data (same as in the previous step)
brain_anatomy_data = {
    "Frontal Lobe": "Involved in planning, organizing, problem solving, selective attention, personality, and a variety of higher cognitive functions.",
    "Parietal Lobe": "Processes sensory information such as touch, temperature, pain, and pressure. Also involved in spatial navigation and perception.",
    "Temporal Lobe": "Associated with processing auditory information, memory, and language comprehension (Wernicke's area).",
    "Occipital Lobe": "Primarily responsible for processing visual information.",
    "Cerebellum": "Coordinates voluntary movements such as posture, balance, coordination, and speech, resulting in smooth and balanced muscular activity.",
    "Brainstem": "Connects the cerebrum and cerebellum to the spinal cord. Controls basic life functions like breathing, heart rate, and blood pressure."
}

# HTML template with embedded JavaScript
html_template = """
<!DOCTYPE html>
<html>
<head>
    <title>Interactive Brain Model</title>
    <style>
        body { margin: 0; overflow: hidden; }
        canvas { display: block; }
        #info {
            position: absolute;
            top: 10px;
            left: 10px;
            background: rgba(255, 255, 255, 0.8);
            padding: 10px;
            border-radius: 5px;
            font-family: sans-serif;
            max-width: 300px;
        }
    </style>
</head>
<body>
    <div id="info">Click on the brain model to see information.</div>
    <canvas id="brainCanvas"></canvas>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/OBJLoader.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>

    <script>
        const brainAnatomyData = {{ brain_anatomy_data | tojson }};

        const scene = new THREE.Scene();
        const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
        const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('brainCanvas') });
        renderer.setSize(window.innerWidth, window.innerHeight);

        // Add lights
        const ambientLight = new THREE.AmbientLight(0x404040); // Soft white light
        scene.add(ambientLight);
        const directionalLight = new THREE.DirectionalLight(0xffffff, 0.5);
        directionalLight.position.set(0, 1, 0);
        scene.add(directionalLight);

        // Load OBJ model
        const loader = new THREE.OBJLoader();
        let brainModel;
        loader.load(
            'brain_model.obj', // Assuming brain_model.obj is in the same directory or served correctly
            function (object) {
                brainModel = object;
                // Center the model
                const box = new THREE.Box3().setFromObject(brainModel);
                const center = box.getCenter(new THREE.Vector3());
                brainModel.position.sub(center);

                scene.add(brainModel);
            },
            function (xhr) {
                console.log((xhr.loaded / xhr.total * 100) + '% loaded');
            },
            function (error) {
                console.error('An error occurred while loading the model:', error);
                document.getElementById('info').innerText = 'Error loading brain model.';
            }
        );

        camera.position.z = 5;

        // Orbit Controls
        const controls = new THREE.OrbitControls(camera, renderer.domElement);
        controls.enableDamping = true; // an animation loop is required when either damping or auto-rotation are enabled
        controls.dampingFactor = 0.25;
        controls.screenSpacePanning = false;
        controls.maxPolarAngle = Math.PI / 2;

        // Raycaster for click detection
        const raycaster = new THREE.Raycaster();
        const mouse = new THREE.Vector2();

        function onMouseClick(event) {
            // Calculate mouse position in normalized device coordinates (-1 to +1)
            mouse.x = (event.clientX / window.innerWidth) * 2 - 1;
            mouse.y = - (event.clientY / window.innerHeight) * 2 + 1;

            // Update the picking ray with the camera and mouse position
            raycaster.setFromCamera(mouse, camera);

            // Calculate objects intersecting the picking ray
            if (brainModel) {
                const intersects = raycaster.intersectObject(brainModel, true);

                if (intersects.length > 0) {
                    // A basic model won't have distinct parts for specific regions.
                    // We'll display general brain info as a fallback or if a specific region can't be identified.
                    const infoDiv = document.getElementById('info');
                    // In a more complex model, you might check intersects[0].object.name
                    // For this basic model, we'll display general info or info about a broad region if possible.
                    // Since we don't have detailed regions, we'll just show general info or info related to the model itself.
                    // Acknowledge the limitation again to the user.
                     infoDiv.innerHTML = 'Clicked on the brain model. <br> Note: This basic model does not have detailed regions to click on individually. <br> General Brain Info: <br>' + JSON.stringify(brainAnatomyData, null, 2).replace(/\\n/g, '<br>').replace(/{/g, '').replace(/}/g, '').replace(/"/g, '');

                } else {
                    document.getElementById('info').innerText = 'Click on the brain model to see information.';
                }
            }
        }

        window.addEventListener('click', onMouseClick, false);

        // Handle window resize
        window.addEventListener('resize', onWindowResize, false);
        function onWindowResize() {
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        }

        // Animation loop
        function animate() {
            requestAnimationFrame(animate);
            controls.update(); // only required if controls.enableDamping = true, or if controls.autoRotate = true
            renderer.render(scene, camera);
        }
        animate();

    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(html_template, brain_anatomy_data=brain_anatomy_data)

# To run this in Colab, you would typically use ngrok or a similar service
# to expose the Flask server running on a local port.
# For demonstration, we'll just show the Flask app structure.
# To actually run and access this, you would add:
# from google.colab.output import eval_js
# print(eval_js('google.colab.kernel.proxyPort(5000)'))
# app.run(port=5000, debug=True)
