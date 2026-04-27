using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using UnityEngine;
using System.Collections.Generic;
using System;

public class PythonFeedbackReceiver : MonoBehaviour
{
    public int listenPort = 5007;

    public static string lastDetectedObject = "none";
    public static int    lastDetectedCount  = 0;
    public static bool   objectDetected     = false;
    public BoundingBox boxScript;

    private UdpClient    _udpClient;
    private Thread       _listenThread;
    private Queue<string> _mainThreadQueue = new Queue<string>();

    public float scaleFactor = 1.0f;


    void Start()
    {
        _udpClient   = new UdpClient(listenPort);
        _listenThread = new Thread(ListenLoop) { IsBackground = true };
        _listenThread.Start();
        Debug.Log($"[PythonFeedback] Listening on port {listenPort}");
    }

    void ListenLoop()
    {
        IPEndPoint endpoint = new IPEndPoint(IPAddress.Any, listenPort);
        while (true)
        {
            try
            {
                byte[] data = _udpClient.Receive(ref endpoint);
                if (data != null && data.Length > 0)
                {
                    string msg = Encoding.UTF8.GetString(data);
                    
                    // Push to queue for the Main Thread (Update) to handle
                    lock(_mainThreadQueue) 
                    {
                        _mainThreadQueue.Enqueue(msg);
                    }
                }
            }
            catch (System.Exception e)
            {
                Debug.LogWarning($"[PythonFeedback] Receive error: {e.Message}");
            }
        }
    }

    void Update()
    {
        // Process the queue on the Main Thread so we can safely interact with Unity
        lock(_mainThreadQueue)
        {
            while(_mainThreadQueue.Count > 0)
            {
                string msg = _mainThreadQueue.Dequeue();
                ParseMessage(msg);
            }
        }
    }

    void ParseMessage(string msg)
    {
        string[] parts = msg.Split(':');
            
        // Handle the Objectron coordinates
        if (parts[0] == "CHAIR_BOX" && parts.Length > 1)
        {
            if (boxScript != null)
            {
                boxScript.UpdateBox(parts[1]);
            }
        }
    }

    void OnApplicationQuit()
    {
        // Thread.Abort is deprecated in some .NET versions, 
        // but closing the client usually breaks the Receive() block.
        if (_udpClient != null) _udpClient.Close();
        if (_listenThread != null && _listenThread.IsAlive) _listenThread.Join(100);
    }
}