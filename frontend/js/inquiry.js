// 문의하기 (기존 BBQ 앱 기능): 문의 내역 → 글쓰기(유형·제목·내용·사진) → 상세
import { createInquiry, getInquiries, getInquiry, getInquiryTypes } from "./api.js";
import { createElement, formatDateTime, getUserKey, showToast } from "./dom.js";

const MAX_IMAGE_MB = 5;
const ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp", "image/gif"];

const listScreen = document.getElementById("inquiryListScreen");
const writeScreen = document.getElementById("inquiryWriteScreen");
const detailScreen = document.getElementById("inquiryDetailScreen");

const inquiryList = document.getElementById("inquiryList");
const inquiryEmpty = document.getElementById("inquiryEmpty");
const inquiryDetail = document.getElementById("inquiryDetail");

const inquiryForm = document.getElementById("inquiryForm");
const typeSelect = document.getElementById("inquiryTypeSelect");
const titleInput = document.getElementById("inquiryTitleInput");
const contentInput = document.getElementById("inquiryContentInput");
const contentCounter = document.getElementById("contentCounter");
const imageInput = document.getElementById("inquiryImageInput");
const photoCount = document.getElementById("photoCount");
const photoPreview = document.getElementById("photoPreview");
const photoPreviewImage = document.getElementById("photoPreviewImage");
const photoRemoveButton = document.getElementById("photoRemoveButton");
const submitButton = document.getElementById("submitInquiryButton");

const userKey = getUserKey();
const screenStack = [];
let selectedImage = null;
let isSubmitting = false;

// ---------- 화면 이동 ----------
function pushScreen(screen) {
  screen.hidden = false;
  screenStack.push(screen);
}

function popScreen() {
  const screen = screenStack.pop();
  if (screen) screen.hidden = true;
}

export function openInquiry() {
  pushScreen(listScreen);
  loadInquiryList();
}

// ---------- 문의 내역 ----------
function createStatusBadge(status) {
  const className = status === "답변완료" ? "status-badge status-badge--done" : "status-badge";
  return createElement("span", { className, text: status });
}

async function loadInquiryList() {
  try {
    const inquiries = await getInquiries(userKey);
    inquiryEmpty.hidden = inquiries.length > 0;
    inquiryList.replaceChildren(
      ...inquiries.map((inquiry) =>
        createElement("li", {}, [
          createElement(
            "button",
            { className: "inquiry-item", attributes: { type: "button" }, onClick: () => openDetail(inquiry.inquiryId) },
            [
              createElement("span", { className: "inquiry-item__meta" }, [
                createElement("span", { className: "type-badge", text: inquiry.inquiryType }),
                createElement("span", { text: formatDateTime(inquiry.createdAt) }),
                inquiry.hasImage ? createElement("span", { text: "📷" }) : null,
                createStatusBadge(inquiry.status),
              ]),
              createElement("span", { className: "inquiry-item__title", text: inquiry.title }),
            ],
          ),
        ]),
      ),
    );
  } catch (error) {
    showToast(error.message);
  }
}

// ---------- 상세 ----------
async function openDetail(inquiryId) {
  pushScreen(detailScreen);
  inquiryDetail.replaceChildren();
  try {
    const inquiry = await getInquiry(inquiryId, userKey);
    inquiryDetail.replaceChildren(
      createElement("div", { className: "detail-header" }, [
        createElement("div", { className: "inquiry-item__meta" }, [
          createElement("span", { className: "type-badge", text: inquiry.inquiryType }),
          createStatusBadge(inquiry.status),
        ]),
        createElement("h2", { className: "detail-header__title", text: inquiry.title }),
        createElement("span", { className: "detail-header__date", text: formatDateTime(inquiry.createdAt) }),
      ]),
      createElement("div", { className: "detail-content", text: inquiry.content }),
      inquiry.imageUrl
        ? createElement("img", { className: "detail-image", attributes: { src: inquiry.imageUrl, alt: "첨부 이미지" } })
        : null,
      createElement("div", { className: "answer-box" }, [
        createElement("div", { className: "answer-box__label", text: "답변" }),
        createElement("p", {
          className: "answer-box__text",
          text: inquiry.answer || "아직 답변이 등록되지 않았어요.\n확인 후 빠르게 답변드릴게요.",
        }),
      ]),
    );
  } catch (error) {
    showToast(error.message);
    popScreen();
  }
}

// ---------- 글쓰기 ----------
function resetForm() {
  inquiryForm.reset();
  contentCounter.textContent = "0";
  clearImage();
  updateSubmitButton();
}

function openWrite() {
  resetForm();
  pushScreen(writeScreen);
}

function isFormValid() {
  return typeSelect.value !== "" && titleInput.value.trim() !== "" && contentInput.value.trim() !== "";
}

function updateSubmitButton() {
  submitButton.disabled = isSubmitting || !isFormValid();
}

function clearImage() {
  selectedImage = null;
  imageInput.value = "";
  if (photoPreviewImage.src) URL.revokeObjectURL(photoPreviewImage.src);
  photoPreviewImage.removeAttribute("src");
  photoPreview.hidden = true;
  photoCount.textContent = "0/1";
}

function handleImageChange() {
  const file = imageInput.files?.[0];
  if (!file) return;
  if (!ALLOWED_IMAGE_TYPES.includes(file.type)) {
    showToast("JPG, PNG, WEBP, GIF 이미지만 첨부할 수 있어요.");
    imageInput.value = "";
    return;
  }
  if (file.size > MAX_IMAGE_MB * 1024 * 1024) {
    showToast(`이미지는 ${MAX_IMAGE_MB}MB 이하만 첨부할 수 있어요.`);
    imageInput.value = "";
    return;
  }
  clearImage();
  selectedImage = file;
  photoPreviewImage.src = URL.createObjectURL(file);
  photoPreview.hidden = false;
  photoCount.textContent = "1/1";
}

async function handleSubmit(event) {
  event.preventDefault();
  if (!isFormValid() || isSubmitting) return;

  isSubmitting = true;
  updateSubmitButton();

  const formData = new FormData();
  formData.append("userKey", userKey);
  formData.append("inquiryType", typeSelect.value);
  formData.append("title", titleInput.value.trim());
  formData.append("content", contentInput.value.trim());
  if (selectedImage) formData.append("image", selectedImage);

  try {
    await createInquiry(formData);
    showToast("문의가 등록되었어요.");
    popScreen();
    loadInquiryList();
  } catch (error) {
    showToast(error.message);
  } finally {
    isSubmitting = false;
    updateSubmitButton();
  }
}

async function loadInquiryTypes() {
  try {
    const inquiryTypes = await getInquiryTypes();
    typeSelect.append(
      ...inquiryTypes.map((item) => createElement("option", { text: item.value, attributes: { value: item.value } })),
    );
  } catch (error) {
    showToast(error.message);
  }
}

export function initInquiry() {
  for (const backButton of document.querySelectorAll('[data-action="back"]')) {
    backButton.addEventListener("click", popScreen);
  }
  document.getElementById("openWriteButton").addEventListener("click", openWrite);

  for (const field of [typeSelect, titleInput, contentInput]) field.addEventListener("input", updateSubmitButton);
  typeSelect.addEventListener("change", updateSubmitButton);
  contentInput.addEventListener("input", () => {
    contentCounter.textContent = String(contentInput.value.length);
  });
  imageInput.addEventListener("change", handleImageChange);
  photoRemoveButton.addEventListener("click", clearImage);
  inquiryForm.addEventListener("submit", handleSubmit);

  loadInquiryTypes();
}
