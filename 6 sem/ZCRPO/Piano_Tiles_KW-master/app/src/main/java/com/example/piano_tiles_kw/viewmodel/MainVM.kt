package com.example.piano_tiles_kw.viewmodel

import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.piano_tiles_kw.model.GameMode
import com.example.piano_tiles_kw.network.ApiResponse
import com.example.piano_tiles_kw.network.GameDataApi
import com.example.piano_tiles_kw.network.RetrofitClient
import kotlinx.coroutines.launch
import retrofit2.Response

class MainVM : ViewModel() {

    private val apiService: GameDataApi = RetrofitClient.apiService

    // Инициализация - загрузка данных с сервера
    init {
        loadDataFromServer()
    }

    private fun loadDataFromServer() {
        viewModelScope.launch {
            try {
                val response = apiService.getGameData()
                if (response.isSuccessful) {
                    response.body()?.let { data ->
                        // Обновляем LiveData
                        data.gameMode?.let {
                            gameMode.postValue(GameMode.valueOf(it))
                        }
                        rainingScore.postValue(data.rainingScore)
                        rainingHighScore.postValue(data.rainingHighScore)
                        classicScore.postValue(data.classicScore)
                        classicHighScore.postValue(data.classicHighScore)
                        arcadeScore.postValue(data.arcadeScore)
                        arcadeHighScore.postValue(data.arcadeHighScore)
                        tiltScore.postValue(data.tiltScore)
                        tiltHighScore.postValue(data.tiltHighScore)
                        toolbarTitle.postValue(data.toolbarTitle)
                    }
                }
            } catch (e: Exception) {
                e.printStackTrace()
                // Можно добавить обработку ошибок, например:
                // _errorMessage.postValue("Failed to load data from server")
            }
        }
    }

    // gameMode
    private val gameMode = MutableLiveData<GameMode>()
    fun getGameMode(): LiveData<GameMode> = gameMode
    fun setGameMode(newMode: GameMode) {
        gameMode.value = newMode
        viewModelScope.launch {
            try {
                apiService.setField("gameMode", mapOf("value" to newMode.name))
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    // raining score
    private val rainingScore = MutableLiveData<Int>()
    fun getRainingScore(): LiveData<Int> = rainingScore
    fun setRainingScore(newScore: Int) {
        rainingScore.value = newScore
        viewModelScope.launch {
            try {
                apiService.setField("rainingScore", mapOf("value" to newScore))
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    // raining highScore
    private val rainingHighScore = MutableLiveData<Int>()
    fun getRainingHighScore(): LiveData<Int> = rainingHighScore
    fun setRainingHighScore(newHighScore: Int) {
        rainingHighScore.value = newHighScore
        viewModelScope.launch {
            try {
                apiService.setField("rainingHighScore", mapOf("value" to newHighScore))
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    // classic score
    private val classicScore = MutableLiveData<Float>()
    fun getClassicScore(): LiveData<Float> = classicScore
    fun setClassicScore(newScore: Float) {
        classicScore.value = newScore
        viewModelScope.launch {
            try {
                apiService.setField("classicScore", mapOf("value" to newScore))
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    // classic highScore
    private val classicHighScore = MutableLiveData<Float>()
    fun getClassicHighScore(): LiveData<Float> = classicHighScore
    fun setClassicHighScore(newHighScore: Float) {
        classicHighScore.value = newHighScore
        viewModelScope.launch {
            try {
                apiService.setField("classicHighScore", mapOf("value" to newHighScore))
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    // arcade score
    private val arcadeScore = MutableLiveData<Int>()
    fun getArcadeScore(): LiveData<Int> = arcadeScore
    fun setArcadeScore(newScore: Int) {
        arcadeScore.value = newScore
        viewModelScope.launch {
            try {
                apiService.setField("arcadeScore", mapOf("value" to newScore))
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    // arcade highScore
    private val arcadeHighScore = MutableLiveData<Int>()
    fun getArcadeHighScore(): LiveData<Int> = arcadeHighScore
    fun setArcadeHighScore(newHighScore: Int) {
        arcadeHighScore.value = newHighScore
        viewModelScope.launch {
            try {
                apiService.setField("arcadeHighScore", mapOf("value" to newHighScore))
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    // tilt score
    private val tiltScore = MutableLiveData<Int>()
    fun getTiltScore(): LiveData<Int> = tiltScore
    fun setTiltScore(newScore: Int) {
        tiltScore.value = newScore
        viewModelScope.launch {
            try {
                apiService.setField("tiltScore", mapOf("value" to newScore))
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    // tilt highScore
    private val tiltHighScore = MutableLiveData<Int>()
    fun getTiltHighScore(): LiveData<Int> = tiltHighScore
    fun setTiltHighScore(newHighScore: Int) {
        tiltHighScore.value = newHighScore
        viewModelScope.launch {
            try {
                apiService.setField("tiltHighScore", mapOf("value" to newHighScore))
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    // toolbarTitle
    private val toolbarTitle = MutableLiveData<String>()
    fun getToolbarTitle(): LiveData<String> = toolbarTitle
    fun setToolbarTitle(newTitle: String) {
        toolbarTitle.value = newTitle
        viewModelScope.launch {
            try {
                apiService.setField("toolbarTitle", mapOf("value" to newTitle))
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    // Обработка ошибок (опционально)
    private val _errorMessage = MutableLiveData<String>()
    val errorMessage: LiveData<String> = _errorMessage
}