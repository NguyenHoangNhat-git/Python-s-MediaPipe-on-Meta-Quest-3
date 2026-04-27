using UnityEngine;

public class BoundingBox : MonoBehaviour
{
    private LineRenderer lineRenderer;
    private MeshRenderer meshRenderer;
    
    private readonly int[] boxIndices = new int[]
    {
        0, 1, 3, 2, 0, // Top face
        4, 5, 7, 6, 4, // Bottom face
        0, 4,          // Connect back-left
        1, 5,          // Connect back-right
        3, 7,          // Connect front-right
        2, 6           // Connect front-left
    };

    private Transform cameraTransform;

    void Awake() 
    {
        lineRenderer = GetComponent<LineRenderer>();
        meshRenderer = GetComponent<MeshRenderer>();

        // 1. Hide the solid cube mesh so we only see the wireframe
        if (meshRenderer != null) meshRenderer.enabled = false;

        // 2. Set up LineRenderer
        lineRenderer.positionCount = boxIndices.Length;
        lineRenderer.startWidth = 0.01f; 
        lineRenderer.endWidth = 0.01f;
        lineRenderer.useWorldSpace = true; // Crucial for TransformPoint to work
        lineRenderer.enabled = false;

        cameraTransform = Camera.main.transform;
    }

    public void UpdateBox(string rawData) 
    {
        string[] cornerStrings = rawData.Split('|');
        if (cornerStrings.Length < 8) return;

        Vector3[] worldCorners = new Vector3[8];

        // Get the snapshot of where the camera is RIGHT NOW
        // Note: In a high-latency setup, this will still 'drift' when you move fast
        Quaternion camRotation = cameraTransform.rotation;
        Vector3 camPosition = cameraTransform.position;

        for (int i = 0; i < 8; i++)
        {
            string[] coords = cornerStrings[i].Split(',');
            float x = float.Parse(coords[0]);
            float y = float.Parse(coords[1]);
            float z = float.Parse(coords[2]);

            // MediaPipe Objectron Space: 
            // x: right, y: up (often inverted in vision), z: forward
            Vector3 localPos = new Vector3(x, -y, -z); 

            // Manually calculate the world position to ensure accuracy
            worldCorners[i] = camPosition + (camRotation * localPos);
        }

        for (int i = 0; i < boxIndices.Length; i++)
        {
            lineRenderer.SetPosition(i, worldCorners[boxIndices[i]]);
        }
    }
    
    // Call this if detection is lost to hide the box
    public void Hide() {
        if(lineRenderer != null) lineRenderer.enabled = false;
    }
}