/**
 * 语音识别工具类
 * 使用浏览器原生 Web Speech API
 */

interface SpeechRecognitionEvent extends Event {
  results: SpeechRecognitionResultList
  resultIndex: number
}

interface SpeechRecognitionResultList {
  length: number
  item(index: number): SpeechRecognitionResult
  [index: number]: SpeechRecognitionResult
}

interface SpeechRecognitionResult {
  length: number
  item(index: number): SpeechRecognitionAlternative
  [index: number]: SpeechRecognitionAlternative
  isFinal: boolean
}

interface SpeechRecognitionAlternative {
  transcript: string
  confidence: number
}

declare global {
  interface Window {
    SpeechRecognition: any
    webkitSpeechRecognition: any
  }
}

export class SpeechRecognitionService {
  private recognition: any
  private isListening = false

  constructor() {
    // 检查浏览器是否支持 Web Speech API
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition

    if (!SpeechRecognition) {
      console.warn('浏览器不支持语音识别')
      return
    }

    this.recognition = new SpeechRecognition()
    this.recognition.lang = 'zh-CN' // 设置为中文
    this.recognition.continuous = false // 不连续识别
    this.recognition.interimResults = false // 不返回中间结果
  }

  /**
   * 检查是否支持语音识别
   */
  static isSupported(): boolean {
    return !!(window.SpeechRecognition || window.webkitSpeechRecognition)
  }

  /**
   * 开始语音识别
   * @param onResult 识别结果回调
   * @param onError 错误回调
   */
  start(onResult: (text: string) => void, onError?: (error: string) => void) {
    if (!this.recognition) {
      onError?.('浏览器不支持语音识别')
      return
    }

    if (this.isListening) {
      return
    }

    this.isListening = true

    this.recognition.onresult = (event: SpeechRecognitionEvent) => {
      const transcript = event.results[0][0].transcript
      console.log('✅ 语音识别成功:', transcript)
      onResult(transcript)
    }

    this.recognition.onerror = (event: any) => {
      this.isListening = false
      let errorMessage = '语音识别失败'

      console.error('❌ 语音识别错误:', event.error, event)

      switch (event.error) {
        case 'no-speech':
          errorMessage = '未检测到语音输入，请重新尝试'
          break
        case 'audio-capture':
          errorMessage = '无法访问麦克风，请检查设备'
          break
        case 'not-allowed':
          errorMessage = '麦克风权限被拒绝，请在浏览器设置中允许麦克风访问'
          break
        case 'network':
          errorMessage = '网络连接失败，语音识别需要联网。请检查：1) 网络连接是否正常 2) 是否能访问 Google 服务 3) 浏览器是否使用 HTTPS'
          break
        case 'service-not-allowed':
          errorMessage = '语音识别服务不可用，可能是网络问题或浏览器限制'
          break
        case 'aborted':
          errorMessage = '语音识别被中止'
          break
        default:
          errorMessage = `语音识别错误: ${event.error}`
      }

      onError?.(errorMessage)
    }

    this.recognition.onend = () => {
      console.log('🎤 语音识别结束')
      this.isListening = false
    }

    this.recognition.onstart = () => {
      console.log('🎤 语音识别开始')
    }

    try {
      console.log('🎤 启动语音识别...')
      this.recognition.start()
    } catch (error) {
      this.isListening = false
      console.error('❌ 启动语音识别失败:', error)
      onError?.('启动语音识别失败: ' + (error instanceof Error ? error.message : String(error)))
    }
  }

  /**
   * 停止语音识别
   */
  stop() {
    if (this.recognition && this.isListening) {
      this.recognition.stop()
      this.isListening = false
    }
  }

  /**
   * 获取当前是否正在监听
   */
  getIsListening(): boolean {
    return this.isListening
  }
}
