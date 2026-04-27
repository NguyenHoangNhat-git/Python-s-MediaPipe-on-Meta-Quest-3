    using System.Net.Sockets;
    using System.Text;
    using UnityEngine;

    public class QuestDataSender : MonoBehaviour
    {
        public string IP = "127.0.0.1";
        public int port = 5006;
        UdpClient client;

        [Header("Hand References")]
        public OVRHand leftHand;
        public OVRHand rightHand; // Add this!

        void Start() 
        {
            client = new UdpClient();
        }

        void Update()
        {
            // Debug.Log("Pulse");
            // Process each hand independently
            if (leftHand != null) SendData(leftHand, "L");
            if (rightHand != null) SendData(rightHand, "R");

            if (PythonFeedbackReceiver.objectDetected)
            {
                Debug.Log($"Chair in scene! Count: {PythonFeedbackReceiver.lastDetectedCount}");
                // Trigger game logic, UI, haptics, etc.
            }
        }

    void SendData(OVRHand hand, string label)
    {
        if (hand == null || !hand.IsTracked) return;

        try 
        {
            Vector3 pos = hand.transform.position;
            
            // Get strengths for all fingers
            float thumbPinch  = hand.GetFingerPinchStrength(OVRHand.HandFinger.Thumb);
            float indexPinch  = hand.GetFingerPinchStrength(OVRHand.HandFinger.Index);
            float middlePinch = hand.GetFingerPinchStrength(OVRHand.HandFinger.Middle);
            float ringPinch   = hand.GetFingerPinchStrength(OVRHand.HandFinger.Ring);
            float pinkyPinch  = hand.GetFingerPinchStrength(OVRHand.HandFinger.Pinky);

            // 1. Pinch Detection (Standard Thumb + Index)
            bool isPinching = hand.GetFingerIsPinching(OVRHand.HandFinger.Index) && indexPinch > 0.7f;

            // 2. Grab Detection (All non-index fingers curled)
            float grabStrength = (middlePinch + ringPinch + pinkyPinch) / 3.0f;
            bool isGrabbing = grabStrength > 0.5f && indexPinch > 0.5f;

            // 3. Exclusive Pointing Logic
            // Index is extended (low strength) AND all others are curled (high strength)
            bool isPointing = indexPinch < 0.2f && 
                            middlePinch > 0.4f && 
                            ringPinch > 0.4f && 
                            pinkyPinch > 0.4f;

            // 4. Construct the Packet
            string data = $"{label}:" +
                        $"{pos.x:F3},{pos.y:F3},{pos.z:F3}:" +
                        $"{indexPinch:F2}:" +
                        $"{(isPinching ? 1 : 0)}:" +
                        $"{(isPointing ? 1 : 0)}:" +
                        $"{grabStrength:F2}:" +
                        $"{(isGrabbing ? 1 : 0)}";
            
            byte[] bytes = Encoding.UTF8.GetBytes(data);
            client.Send(bytes, bytes.Length, IP, port);

            if (Time.frameCount % 30 == 0)
                Debug.Log($"[GUESTURE] {label} -> {(isPointing ? "POINT" : isGrabbing ? "GRAB" : isPinching ? "PINCH" : "IDLE")}");
        }
        catch (System.Exception e)
        {
            Debug.LogError($"Error in SendData {label}: {e.Message}");
        }
    }

        void OnApplicationQuit() => client.Close();
    }