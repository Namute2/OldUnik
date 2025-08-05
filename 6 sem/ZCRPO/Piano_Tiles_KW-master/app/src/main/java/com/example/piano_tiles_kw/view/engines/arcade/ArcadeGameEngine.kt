package com.example.piano_tiles_kw.view.engines.arcade

import android.content.Context
import android.graphics.Color
import android.os.Looper
import android.view.MotionEvent
import android.view.View
import android.widget.ImageView
import com.example.piano_tiles_kw.model.audio.PianoPlayer
import com.example.piano_tiles_kw.model.audio.Song
import com.example.piano_tiles_kw.network.RetrofitClient
import com.example.piano_tiles_kw.repository.GameDataRepository
import com.example.piano_tiles_kw.view.UIThreadWrapper
import com.example.piano_tiles_kw.view.engines.GameEngine
import com.example.piano_tiles_kw.view.engines.TileDrawer
import kotlin.collections.ArrayList
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

class ArcadeGameEngine(
    private val context: Context,
    private val iv: ImageView,
    private val gameListener: GameListener,
    private var numberOfLanes: Int = 4
) : GameEngine(context, iv), View.OnTouchListener {

    private val repository = GameDataRepository(RetrofitClient.apiService)
    private val gameMode = "arcade"
    private var lastScoreUpdateTime = 0L
    private val scoreUpdateInterval = 5000L

    val handler = UIThreadWrapper(this, Looper.getMainLooper(), gameListener)
    val laneWidth = (iv.width.toFloat()) / numberOfLanes
    val laneCenters = ArrayList<Float>()
    val songSelected = Song.values().random()
    val orchestrator = ArcadeTileOrchestrator(
        this,
        handler,
        laneCenters,
        laneWidth,
        iv.height.toFloat(),
        PianoPlayer(context, songSelected)
    )
    var isOver = false

    init {
        iv.setOnTouchListener(this)
        for (i in 1..numberOfLanes) {
            laneCenters.add((i - 0.5f) * laneWidth)
        }
        initiatePaints()
        clearCanvas()
    }

    override fun clearCanvas() {
        mCanvas.drawColor(Color.WHITE)
        for (i in 1 until numberOfLanes) {
            mCanvas.drawLine(
                i * laneWidth.toFloat(),
                0f,
                i * laneWidth.toFloat(),
                iv.height.toFloat(),
                strokePaint
            )
        }
    }

    override fun redraw(drawers: ArrayList<TileDrawer>) {
        clearCanvas()
        drawers.forEach { it.drawTile(mCanvas) }
        gameListener.onScoreChanged(getScore())
        CoroutineScope(Dispatchers.IO).launch {
            updateScoreOnServer()
        }
        iv.invalidate()
    }

    override fun startGame() {
        orchestrator.start()
    }

    override fun stopGame() {
        if (!isOver) {
            isOver = true
            orchestrator.stop()
            gameListener.onEndGame()
            CoroutineScope(Dispatchers.IO).launch {
                updateScoreOnServer(forceUpdate = true)
            }
        }
    }

    override fun pauseGame() {
        orchestrator.pause()
    }

    override fun resumeGame() {
        orchestrator.resume()
    }

    override fun isStopped(): Boolean = isOver

    override fun onTouch(v: View?, event: MotionEvent?): Boolean {
        if (!isOver && event != null) {
            val pointerIndex = event.actionIndex
            when (event.actionMasked) {
                MotionEvent.ACTION_DOWN,
                MotionEvent.ACTION_POINTER_DOWN -> {
                    orchestrator.handleTouch(
                        event.getX(pointerIndex),
                        event.getY(pointerIndex)
                    )
                }
            }
        }
        return true
    }

    override fun getScore(): Number = orchestrator.getScore()

    private suspend fun updateScoreOnServer(forceUpdate: Boolean = false) {
        val currentTime = System.currentTimeMillis()
        if (forceUpdate || currentTime - lastScoreUpdateTime > scoreUpdateInterval) {
            val score = orchestrator.getScore().toInt()

            repository.updateScore(gameMode, score).onSuccess {
                repository.getHighScore(gameMode).onSuccess { highScore ->
                    if (score > highScore) {
                        repository.updateHighScore(gameMode, score)
                    }
                }
            }

            lastScoreUpdateTime = currentTime
        }
    }
}