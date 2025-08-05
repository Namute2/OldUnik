package com.example.piano_tiles_kw.network

import retrofit2.Response
import retrofit2.http.*

interface GameDataApi {
    @GET("api/game-data")
    suspend fun getGameData(): Response<GameDataResponse>

    @POST("api/game-data")
    @Headers("Content-Type: application/json")
    suspend fun updateGameData(@Body data: Map<String, Any>): Response<ApiResponse>

    @GET("api/game-data/{field}")
    suspend fun getField(
        @Path("field") field: String
    ): Response<FieldResponse>

    @POST("api/game-data/{field}")
    @Headers("Content-Type: application/json")
    suspend fun setField(
        @Path("field") field: String,
        @Body request: Map<String, Any>
    ): Response<ApiResponse>
}

data class GameDataResponse(
    val gameMode: String?,
    val rainingScore: Int,
    val rainingHighScore: Int,
    val classicScore: Float,
    val classicHighScore: Float,
    val arcadeScore: Int,
    val arcadeHighScore: Int,
    val tiltScore: Int,
    val tiltHighScore: Int,
    val toolbarTitle: String
)

data class FieldResponse(
    val value: Any
)

data class ApiResponse(
    val status: String,
    val message: String? = null,
    val data: Any? = null
)