# Day 003 - Tasks

## Task 1: Basic Pydantic Validation

Create a User Registration API with validation:

1. Create `UserCreate` model with:
   - `email` (valid email format)
   - `password` (min 8 characters)
   - `age` (must be >= 18)
   - `username` (3-20 chars, alphanumeric only)

2. Create POST `/users/register` endpoint
3. Test with valid and invalid data

**Hint:** Use `EmailStr`, `Field`, and custom validators

---

## Task 2: Nested Models

Build a Blog Post API with nested author data:

1. Create `Author` model: `name`, `email`, `bio`
2. Create `PostCreate` model with nested `author: Author`
3. Add `tags: list[str]` field
4. Validate tags are non-empty strings

**Endpoint:** `POST /posts/`

---

## Task 3: Custom Validators

Implement an E-commerce Product API:

1. Create `ProductCreate` model with:
   - `price`: Must be positive
   - `discount_percentage`: 0-100
   - `final_price`: Must equal price - (price * discount/100)
   
2. Use `@model_validator` to check final_price calculation
3. Return error if calculation is incorrect

---

## Task 4: Optional Fields & Defaults

Create a flexible Profile Update API:

1. All fields optional (user can update any subset)
2. Fields: `bio`, `location`, `website`, `birth_date`
3. Use `None` as default for all
4. Only update provided fields

**Endpoint:** `PATCH /profile/`

---

## Task 5: Model Inheritance

Build a Content Management System:

1. Base class `ContentBase`: `title`, `description`, `is_published`
2. Inherit: `ArticleCreate` adds `word_count`, `author_name`
3. Inherit: `VideoCreate` adds `duration_seconds`, `video_url`
4. Single endpoint accepting either type

---

## 🧪 Assignment

Build a **Hotel Booking API** with:

**Models:**
- `Guest`: email, phone, name, special_requests (optional)
- `Room`: room_number, type, price_per_night, amenities (list)
- `Booking`: guest (nested), room (nested), check_in, check_out, total_price

**Validation Rules:**
- check_out must be after check_in
- total_price = price_per_night × number_of_nights
- Phone must be valid format (10+ digits)
- Email must be valid
- Room type: "standard", "deluxe", "suite"

**Endpoints:**
- `POST /bookings/` - Create booking
- `GET /bookings/{booking_id}` - Get booking details

---

## 🚀 Advanced Challenge

Extend Hotel API with:

1. **Room Availability Check:**
   - Validate room not already booked for dates
   - Query param: `check_availability=true`

2. **Dynamic Pricing:**
   - Weekend rates (Fri-Sat): +20%
   - Weekday rates: standard price
   - Calculate automatically in model validator

3. **Promo Codes:**
   - Add optional `promo_code` field
   - Validate code format (e.g., "SAVE10", "SUMMER20")
   - Apply discount to total_price

---

## Submission Checklist

- [ ] All 5 tasks completed
- [ ] Assignment implemented with all validations
- [ ] Tested validation errors (422 responses)
- [ ] Nested models working correctly
- [ ] Custom validators tested

**Next Day:** Response Models & Serialization
