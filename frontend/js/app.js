// 앱 시작점
import { initChat, restartChat } from "./chat.js";
import { initInquiry, openInquiry } from "./inquiry.js";

initInquiry();
initChat({ openInquiry });

document.getElementById("restartButton").addEventListener("click", restartChat);
