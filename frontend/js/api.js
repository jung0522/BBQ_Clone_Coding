// 백엔드 API 호출 모음
const API_PREFIX = "/api";

async function requestJson(path, options = {}) {
  const response = await fetch(`${API_PREFIX}${path}`, options);
  const isJson = response.headers.get("content-type")?.includes("application/json");
  const body = isJson ? await response.json() : null;

  if (!response.ok) {
    const detail = Array.isArray(body?.detail) ? "입력값을 다시 확인해 주세요." : body?.detail;
    throw new Error(detail || "요청을 처리하지 못했어요. 잠시 후 다시 시도해 주세요.");
  }
  return body;
}

export function getFaqCategories() {
  return requestJson("/chat/faqs");
}

export function getFaqAnswer(faqId) {
  return requestJson(`/chat/faqs/${encodeURIComponent(faqId)}`);
}

export function askQuestion({ sessionId, message, history }) {
  return requestJson("/chat/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ sessionId, message, history }),
  });
}

export function getInquiryTypes() {
  return requestJson("/inquiries/types");
}

export function getInquiries(userKey) {
  return requestJson(`/inquiries?userKey=${encodeURIComponent(userKey)}`);
}

export function getInquiry(inquiryId, userKey) {
  return requestJson(`/inquiries/${inquiryId}?userKey=${encodeURIComponent(userKey)}`);
}

export function createInquiry(formData) {
  return requestJson("/inquiries", { method: "POST", body: formData });
}
