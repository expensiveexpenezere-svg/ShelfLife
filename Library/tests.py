from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from datetime import datetime, time
from unittest.mock import patch
import tablib
from django.utils import timezone

from .models import Book, Category, Loan, Member
from .resources import BookResource


class BookResourceTests(TestCase):
    def test_import_book_with_category_name(self):
        dataset = tablib.Dataset(
            ["Test Book", "Test Author", "Fiction", "9781234567890", 2, 2],
            headers=["title", "author", "category", "isbn", "quantity", "available"],
        )

        result = BookResource().import_data(dataset, dry_run=False, raise_errors=True)

        self.assertFalse(result.has_errors())
        self.assertTrue(Category.objects.filter(name="Fiction").exists())
        self.assertTrue(Book.objects.filter(isbn="9781234567890").exists())
        book = Book.objects.get(isbn="9781234567890")
        self.assertEqual(book.category.name, "Fiction")


class CreateLoanPageTests(TestCase):
    def test_create_loan_page_renders_form_content(self):
        self.client.force_login(User.objects.create_user(username="librarian", password="test-password-123"))
        response = self.client.get(reverse("create_loan"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create Loan")
        self.assertContains(response, "Save Loan")

    def test_loans_page_links_to_create_loan(self):
        self.client.force_login(User.objects.create_user(username="librarian", password="test-password-123"))

        response = self.client.get(reverse("loans"))

        self.assertContains(response, reverse("create_loan"))


class CreateBookPageTests(TestCase):
    def test_create_book_page_renders_form_content(self):
        self.client.force_login(User.objects.create_user(username="librarian", password="test-password-123"))
        response = self.client.get(reverse("create_book"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Add New Book")
        self.assertContains(response, "Save Book")


class MemberModelTests(TestCase):
    def test_member_gets_generated_membership_id(self):
        member = Member.objects.create(
            first_name="Ada",
            last_name="Lovelace",
            email="ada@example.com",
            phone="1234567890",
            address="London",
        )

        self.assertTrue(member.membership_id.startswith("SL"))
        self.assertEqual(len(member.membership_id), 6)


class LoanDueTimeTests(TestCase):
    def create_loan(self):
        category = Category.objects.create(name="Reference")
        book = Book.objects.create(
            title="Timekeeping",
            author="A. Author",
            category=category,
            isbn="9781234567891",
        )
        member = Member.objects.create(
            first_name="Grace",
            last_name="Hopper",
            email="grace@example.com",
            phone="1234567890",
            address="Arlington",
        )
        return Loan.objects.create(
            book=book,
            member=member,
            due_date="2026-08-01",
            due_time=time(17, 30),
        )

    def test_due_time_is_saved_with_a_loan(self):
        loan = self.create_loan()

        loan.refresh_from_db()
        self.assertEqual(loan.due_time, time(17, 30))

    def test_staff_can_update_a_loans_due_time(self):
        loan = self.create_loan()
        self.client.force_login(User.objects.create_user(username="librarian", password="test-password-123"))

        response = self.client.post(reverse("update_loan", args=[loan.id]), {
            "book": loan.book_id,
            "member": loan.member_id,
            "borrow_date": "2026-07-20",
            "due_date": "2026-08-01",
            "due_time": "18:15",
            "return_date": "",
            "status": "approved",
        })

        self.assertRedirects(response, reverse("loans"))
        loan.refresh_from_db()
        self.assertEqual(loan.due_time, time(18, 15))

    def test_late_fee_starts_when_due_time_passes(self):
        loan = self.create_loan()
        loan.due_date = datetime(2026, 8, 1).date()
        loan.due_time = time(9, 59)
        loan.return_date = loan.due_date
        loan.status = "requested"
        loan.save()
        report_time = timezone.make_aware(datetime(2026, 8, 1, 10, 0))

        with patch("Library.models.timezone.now", return_value=report_time):
            self.assertEqual(loan.days_late(), 1)
            self.assertEqual(loan.late_fee(), Loan.LATE_FEE_PER_DAY)
