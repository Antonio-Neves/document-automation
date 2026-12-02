from django.conf import settings
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.generic import TemplateView


class IndexView(TemplateView):
    template_name = 'dashboard/index.html'


class ContractPdfView(TemplateView):
    pdf_template_name = None
    pdf_filename_prefix = None
    page_title = None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = self.page_title
        return context

    def post(self, request, *args, **kwargs):
        from weasyprint import HTML

        fields = {
            key: value.strip()
            for key, value in request.POST.items()
        }
        context = {
            'fields': fields,
            'first_party_gender': self._normalize_gender(fields.get('first_party_gender')),
            'second_party_gender': self._normalize_gender(fields.get('second_party_gender')),
        }

        html_string = render_to_string(
            self.pdf_template_name,
            context,
            request=request,
        )
        pdf_bytes = HTML(
            string=html_string,
            base_url=request.build_absolute_uri('/'),
        ).write_pdf()

        filename = self._pdf_filename()
        output_dir = settings.BASE_DIR / 'contract_files' / 'created_contracts'
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / filename).write_bytes(pdf_bytes)

        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response

    @staticmethod
    def _normalize_gender(value):
        if (value or '').strip().lower() == 'feminine':
            return 'feminine'
        return 'masculine'

    def _pdf_filename(self):
        timestamp = timezone.localtime().strftime('%Y%m%d_%H%M')
        return f'{self.pdf_filename_prefix}_{timestamp}.pdf'


class ContractSaleVehicleCompleteView(ContractPdfView):
    template_name = 'dashboard/contract_sale_vehicle_complete.html'
    pdf_template_name = 'dashboard/contract_sale_vehicle_complete_pdf.html'
    pdf_filename_prefix = 'contract_sale_vehicle_complete'
    page_title = 'Veículo Completo'


class ContractSalePropertyCompleteView(ContractPdfView):
    template_name = 'dashboard/contract_sale_property_complete.html'
    pdf_template_name = 'dashboard/contract_sale_property_complete_pdf.html'
    pdf_filename_prefix = 'contract_sale_property_complete'
    page_title = 'Imóvel Completo'


class ContractSalePropertyDeedView(ContractPdfView):
    template_name = 'dashboard/contract_sale_property_deed.html'
    pdf_template_name = 'dashboard/contract_sale_property_deed_pdf.html'
    pdf_filename_prefix = 'contract_sale_property_deed'
    page_title = 'Imóvel Registrado'


class ContractSalePropertySimpleView(ContractPdfView):
    template_name = 'dashboard/contract_sale_property_simple.html'
    pdf_template_name = 'dashboard/contract_sale_property_simple_pdf.html'
    pdf_filename_prefix = 'contract_sale_property_simple'
    page_title = 'Imóvel Simples'


class ContractSalePropertyPartView(ContractPdfView):
    template_name = 'dashboard/contract_sale_property_part.html'
    pdf_template_name = 'dashboard/contract_sale_property_part_pdf.html'
    pdf_filename_prefix = 'contract_sale_property_part'
    page_title = 'Parte de Imóvel'


class ContractRentPropertyResidentialView(ContractPdfView):
    template_name = 'dashboard/contract_rent_property_residential.html'
    pdf_template_name = 'dashboard/contract_rent_property_residential_pdf.html'
    pdf_filename_prefix = 'contract_rent_property_residential'
    page_title = 'Locação de Imóvel Residencial'
