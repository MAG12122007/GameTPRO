using System;
using TMPro;
using Unity.Mathematics;
using UnityEngine;
using UnityEngine.SceneManagement;

public class Game : MonoBehaviour
{
    public static Game Instance;

    private void Awake()
    {
        if (Instance == null)
        {
            Instance = this;
        }
        else
        {
            Destroy(gameObject);
            return;
        }
        DontDestroyOnLoad(gameObject);
    }

    public TextMeshProUGUI timerText;
    public static float currentTime = 358f;
    public static bool isRunning = true;
    public static int fredPlace = 3;

    public GameObject camwo;
    public GameObject camwc;
    public GameObject camwi;
    public GameObject pause;

    private GameObject actSc;


    // Start is called once before the first execution of Update after the MonoBehaviour is created
    void Start()
    {
        Game.Instance.gameObject.SetActive(true);
    }

    // Update is called once per frame
    void Update()
    {
        if (Input.GetKeyDown(KeyCode.Escape) && !camwi.activeSelf)
        {
            isRunning = !isRunning;
            pause.SetActive(isRunning);
            if (!isRunning)
            {
                if (camwo.activeSelf)
                {
                    actSc = camwo;
                    camwo.SetActive(false);
                }
                else
                {
                    actSc = camwc;
                    camwc.SetActive(false);
                }
                pause.SetActive(true);
            }
            else
            {
                pause.SetActive(false);
                actSc.SetActive(true);
            }
        }
        else
        {
            if (isRunning)
            {
                currentTime -= Time.deltaTime;
                if (currentTime <= 0)
                {
                    currentTime = 0;
                    isRunning = false;
                    Win();// Вызываем действие по окончании
                }
                if (SceneManager.GetActiveScene().buildIndex == 2) UpdateDisplay();
                if (SceneManager.GetActiveScene().buildIndex != 2)
                {
                    if (SceneManager.GetActiveScene().buildIndex == fredPlace)
                    {
                        camwo.SetActive(false);
                        camwi.SetActive(true);
                    }
                    else
                    {
                        camwo.SetActive(true);
                        camwi.SetActive(false);
                    }
                }
                Move();
            }
        }
        if (fredPlace == 2)
        {
            isRunning = false;
            camwo.SetActive(false);
            camwi.SetActive(true);
        }
    }


    public void SetCamWo( bool ch)
    {
        if(ch) camwo.SetActive(true);
        else camwo.SetActive(false);
    }

    public void SetCamWi(bool ch)
    {
        if (ch) camwi.SetActive(true);
        else camwi.SetActive(false);
    }

    public int FredPos()
    {
        return fredPlace;
    }

    public float CurTime()
    {
        return currentTime;
    }

    public void SetFred(int n)
    {
        fredPlace = n;
    }

    public void SetCurTime(float n)
    {
        currentTime = n;
    }

    public bool IsRun()
    {
        return isRunning;
    }

    void Move()
    {
        System.Random random = new System.Random();
        if ((fredPlace == 7 || fredPlace == 10) && camwo.activeSelf && Mathf.FloorToInt(currentTime % 60) % 10 == 0)
        {
            fredPlace = 2;
        }
        else if (Mathf.FloorToInt(currentTime % 60) % 10 == 0)
        {
            fredPlace = random.Next(3, 14);
        }

    }

    void UpdateDisplay()
    {
        int minutes = Mathf.FloorToInt(currentTime / 60);
        int seconds = Mathf.FloorToInt(currentTime % 60);
        timerText.text = string.Format("{0:00}:{1:00}", minutes, seconds);
    }

    void Win()
    {
        SceneManager.LoadScene(14);
    }

    public void OpenCam()
    {
        Game.Instance.gameObject.SetActive(false);
        SceneManager.LoadScene(3);
    }

    public void CloseCam()
    {
        SceneManager.LoadScene(2);
    }

    public void CloseDoor()
    {
        camwo.SetActive(false);
        camwc.SetActive(true);
    }
    public void OpenDoor()
    {
        camwo.SetActive(true);
        camwc.SetActive(false);
    }

    public void Conti()
    {
        pause.SetActive(false);
        actSc.SetActive(true);
        isRunning = !isRunning;
    }

    public void MainMenu()
    {
        Game manager = Game.Instance;
        manager.SetCurTime(360);
        Destroy(Game.Instance.gameObject);
        SceneManager.LoadScene(0);
    }
    public void CloseApp()
    {
        Application.Quit();
    }

}
