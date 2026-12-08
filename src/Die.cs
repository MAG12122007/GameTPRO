using UnityEngine;
using UnityEngine.SceneManagement;

public class Die : MonoBehaviour
{
    // Start is called once before the first execution of Update after the MonoBehaviour is created
    void Start()
    {
        
    }

    // Update is called once per frame
    void Update()
    {
        if (Input.GetKeyDown(KeyCode.Return))
        {
            Game manager = Game.Instance;
            manager.SetCurTime(360);
            Destroy(Game.Instance.gameObject);
            SceneManager.LoadScene(0);
        }
    }
}
