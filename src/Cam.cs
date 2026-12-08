using Unity.VisualScripting;
using UnityEngine;
using UnityEngine.SceneManagement;

public class Cam : MonoBehaviour
{

    public GameObject camwo;
    public GameObject camwi;

    private static float currentTime;
    private bool isRunning;
    private static int fredPlace;

    // Start is called once before the first execution of Update after the MonoBehaviour is created
    void Start()
    {
        Game manager = Game.Instance;
        currentTime = manager.CurTime();
        Debug.Log(manager.CurTime());
        fredPlace = manager.FredPos();
        isRunning = manager.IsRun();
    }

    // Update is called once per frame
    void Update()
    {
        //Game.Instance.gameObject.SetActive(false);
        if (SceneManager.GetActiveScene().buildIndex != 14)
        {
            currentTime -= Time.deltaTime;
            Debug.Log(currentTime);
            if (currentTime <= 0)
            {
                currentTime = 0;
                isRunning = false;
                Win();// Вызываем действие по окончании
            }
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
        }
        else
        {
            if (Input.GetKeyDown(KeyCode.Return))
            {
                SceneManager.LoadScene(0);
            }
        }
        Move();
        if (fredPlace == 2)
        {
            isRunning = false;
            camwo.SetActive(false);
            camwi.SetActive(true);
        }
    }
    void Win()
    {
        Game manager = Game.Instance;
        manager.SetCurTime(360);
        Destroy(Game.Instance.gameObject);
        SceneManager.LoadScene(14);
    }

    void Move()
    {
        System.Random random = new System.Random();
        if (Mathf.FloorToInt(currentTime % 60) == 0)
        {
            fredPlace = random.Next(2, 14);
        }
        else if (Mathf.FloorToInt(currentTime % 60) % 10 == 0)
        {
            fredPlace = random.Next(3, 14);
        }

    }
    public void Cam1A()
    {
        Game manager = Game.Instance;
        manager.SetFred(fredPlace);
        manager.SetCurTime(currentTime);
        Game.Instance.gameObject.SetActive(false);
        SceneManager.LoadScene(3);
    }

    public void Cam1B()
    {
        Game manager = Game.Instance;
        manager.SetFred(fredPlace);
        manager.SetCurTime(currentTime);
        Game.Instance.gameObject.SetActive(false);
        SceneManager.LoadScene(4);
    }

    public void Cam1C()
    {
        Game manager = Game.Instance;
        manager.SetFred(fredPlace);
        manager.SetCurTime(currentTime);
        Game.Instance.gameObject.SetActive(false);
        SceneManager.LoadScene(5);
    }

    public void Cam2A()
    {
        Game manager = Game.Instance;
        manager.SetFred(fredPlace);
        manager.SetCurTime(currentTime);
        Game.Instance.gameObject.SetActive(false);
        SceneManager.LoadScene(6);
    }

    public void Cam2B()
    {
        Game manager = Game.Instance;
        manager.SetFred(fredPlace);
        manager.SetCurTime(currentTime);
        Game.Instance.gameObject.SetActive(false);
        SceneManager.LoadScene(7);
    }

    public void Cam3()
    {
        Game manager = Game.Instance;
        manager.SetFred(fredPlace);
        manager.SetCurTime(currentTime);
        Game.Instance.gameObject.SetActive(false);
        SceneManager.LoadScene(8);
    }

    public void Cam4A()
    {
        Game manager = Game.Instance;
        manager.SetFred(fredPlace);
        manager.SetCurTime(currentTime);
        Game.Instance.gameObject.SetActive(false);
        SceneManager.LoadScene(9);
    }

    public void Cam4B()
    {
        Game manager = Game.Instance;
        manager.SetFred(fredPlace);
        manager.SetCurTime(currentTime);
        Game.Instance.gameObject.SetActive(false);
        SceneManager.LoadScene(10);
    }

    public void Cam5()
    {
        Game manager = Game.Instance;
        manager.SetFred(fredPlace);
        manager.SetCurTime(currentTime);
        Game.Instance.gameObject.SetActive(false);
        SceneManager.LoadScene(11);
    }

    public void Cam6()
    {
        Game manager = Game.Instance;
        manager.SetFred(fredPlace);
        manager.SetCurTime(currentTime);
        Game.Instance.gameObject.SetActive(false);
        SceneManager.LoadScene(12);
    }

    public void Cam7()
    {
        Game manager = Game.Instance;
        manager.SetFred(fredPlace);
        manager.SetCurTime(currentTime);
        Game.Instance.gameObject.SetActive(false);
        SceneManager.LoadScene(13);
    }

    public void OpenCam()
    {
        Game manager = Game.Instance;
        manager.SetFred(fredPlace);
        manager.SetCurTime(currentTime);
        Game.Instance.gameObject.SetActive(false);
        SceneManager.LoadScene(3);
    }

    public void CloseCam()
    {
        Game manager = Game.Instance;
        manager.SetFred(fredPlace);
        manager.SetCurTime(currentTime);
        Game.Instance.gameObject.SetActive(true);
        SceneManager.LoadScene(2);
    }

}
