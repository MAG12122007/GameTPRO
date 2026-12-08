using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Audio; //Работа с аудио
using UnityEngine.SceneManagement; //Работа со сценами
using UnityEngine.UI; //Работа с интерфейсами

public class MainMenu : MonoBehaviour
{

    public bool isOpened = false; //Открыто ли меню
    public float volume = 0; //Громкость
    public int quality = 0; //Качество
    public Slider volumeSlider; //Регулятор громкости
    public Dropdown resDropdown; // выпадающая менюшка
    public int minHeight = 720; // фильтр разрешения экрана по высоте, включая это
    public Button applyButton; // кнопка "Применить"
    public Toggle fullscreenToggle; // переключатель полноэкранный/оконный режим

    private Resolution[] resolutionsList;
    private int resolutionsList_id;

    string ResToString(Resolution res)
    {
        return res.width + " x " + res.height;
    }

    void SetID()
    {
        applyButton.interactable = true;
        resolutionsList_id = resDropdown.value;
    }

    void ApplyResolution()
    {
        applyButton.interactable = false;
        Screen.SetResolution(resolutionsList[resolutionsList_id].width, resolutionsList[resolutionsList_id].height, fullscreenToggle.isOn);
    }

    void ReBuildResolutionsList()
    {
        int x = 0;
        foreach (Resolution element in resolutionsList)
        {
            if (element.height >= minHeight) x++;
        }
        Resolution[] pureArray = new Resolution[x];
        x = 0;
        foreach (Resolution element in resolutionsList)
        {
            if (element.height >= minHeight)
            {
                pureArray[x] = element;
                x++;
            }
        }
        resolutionsList = new Resolution[pureArray.Length];
        for (int i = 0; i < resolutionsList.Length; i++)
        {
            resolutionsList[i] = pureArray[i];
        }
    }

    // Start is called once before the first execution of Update after the MonoBehaviour is created
    void Start()
    {
        resolutionsList = Screen.resolutions;
        ReBuildResolutionsList();
        //SetDropdownMenu();
        //fullscreenToggle.isOn = Screen.fullScreen;
    }

    // Update is called once per frame
    void Update()
    {
        
    }

    public void ChangeVolume(float val) //Изменение звука
    {
        volume = val;
    }

    public void StartGame()
    {
        SceneManager.LoadScene(1); //Начало игры
    }

    public void QuitGame()
    {
        Application.Quit(); //Закрытие игры. В редакторе, кончено, она закрыта не будет, поэтому для проверки можно использовать Debug.Log();
    }

}
