package com.example.piano_tiles_kw.repository

import com.example.piano_tiles_kw.network.ApiResponse
import com.example.piano_tiles_kw.network.FieldResponse
import com.example.piano_tiles_kw.network.GameDataApi
import com.example.piano_tiles_kw.network.GameDataResponse
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import retrofit2.Response
import java.io.IOException

class GameDataRepository(private val apiService: GameDataApi) {
    suspend fun updateScore(gameMode: String, score: Number): Result<ApiResponse> {
        return try {
            val response = apiService.setField(
                "${gameMode}Score",
                mapOf("value" to score)
            )
            if (response.isSuccessful) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception("Server error"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun updateHighScore(gameMode: String, highScore: Number): Result<ApiResponse> {
        return try {
            val response = apiService.setField(
                "${gameMode}HighScore",
                mapOf("value" to highScore)
            )
            if (response.isSuccessful) {
                Result.success(response.body()!!)
            } else {
                Result.failure(Exception("Server error"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun getHighScore(gameMode: String): Result<Int> {
        return try {
            val response = apiService.getField("${gameMode}HighScore")
            if (response.isSuccessful) {
                Result.success(response.body()?.value.toString().toInt())
            } else {
                Result.failure(Exception("Server error"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}