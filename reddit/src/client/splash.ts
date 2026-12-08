// The post's launch screen: the app needs the whole screen, so "Start drawing" opens it in expanded mode.
import {requestExpandedMode} from '@devvit/web/client'

const startBtn = document.getElementById('start-btn') as HTMLButtonElement
startBtn.addEventListener('click', ev => requestExpandedMode(ev, 'game'))
