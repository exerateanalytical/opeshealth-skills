<?php

namespace Tests\Feature\Fhir;

use App\Http\Controllers\Api\Fhir\FhirIngestController;
use App\Http\Controllers\Api\Mobile\MobileConsentRequestController;
use App\Models\Appointment;
use App\Models\ConsentGrant;
use App\Models\Facility;
use App\Models\FacilityRoleAssignment;
use App\Models\IntegrationClient;
use App\Models\PartnerObservation;
use App\Models\Patient;
use App\Models\Role;
use App\Models\User;
use Database\Seeders\AccountCategoriesSeeder;
use Database\Seeders\DashboardProfilesSeeder;
use Database\Seeders\RolesSeeder;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Tests\TestCase;
use Tests\Traits\WithMobileAuth;

class PartnerReceiptTraceTest extends TestCase
{
    use RefreshDatabase, WithMobileAuth;

    public function test_an_authorized_partner_write_reaches_only_its_patients_authenticated_chart(): void
    {
        $facility = Facility::factory()->create(['name' => 'Synthetic sending facility']);
        $credential = bin2hex(random_bytes(32));
        $client = IntegrationClient::factory()->create([
            'facility_id' => $facility->id,
            'client_secret' => hash('sha256', $credential),
            'name' => 'Synthetic OPES Triage partner',
            'scopes' => [FhirIngestController::SCOPE_OBSERVATION],
        ]);
        $target = Patient::factory()->create(['is_demo' => false, 'health_id' => 'OC-SYN-PARTNER-1']);
        $control = Patient::factory()->create(['is_demo' => false, 'health_id' => 'OC-SYN-PARTNER-2']);
        ConsentGrant::create([
            'patient_id' => $target->id, 'facility_id' => $facility->id,
            'status' => 'active', 'scope' => ['clinical:write'], 'authorizing_actor' => 'patient',
            'expires_at' => now()->addDay(), 'is_demo' => false,
        ]);
        $token = $this->postJson('/api/v1/connect/auth/token', [
            'client_id' => $client->client_id,
            'client_secret' => $credential,
            'grant_type' => 'client_credentials',
        ])->assertOk()->assertJsonPath('token_type', 'Bearer')->json('access_token');
        $observation = $this->documentedObservation($target);

        $send = function (array $payload, string $key) use ($token) {
            return $this->postJson('/api/fhir/R4/Observation', $payload, [
                'Authorization' => 'Bearer '.$token,
                'Idempotency-Key' => $key,
                'Content-Type' => 'application/fhir+json',
                'Accept' => 'application/fhir+json',
            ]);
        };
        $key = 'synthetic-partner-first-reading';
        $first = $send($observation, $key)->assertCreated()
            ->assertJsonPath('meta.security.0.code', 'partner_reported');
        $id = $first->json('id');
        $this->assertNotEmpty($id);
        $send($observation, $key)->assertCreated()
            ->assertJsonPath('id', $id)->assertHeader('X-Cache-Idempotency', 'HIT');
        $changed = $observation;
        $changed['valueQuantity']['value']++;
        $send($changed, $key)->assertConflict();

        $notConsented = $observation;
        $notConsented['subject']['identifier']['value'] = $control->health_id;
        $refused = $send($notConsented, 'synthetic-partner-no-grant')->assertNotFound();
        $unknown = $observation;
        $unknown['subject']['identifier']['value'] = 'OC-SYN-MISSING';
        $unmatched = $send($unknown, 'synthetic-partner-no-match')->assertNotFound();
        $this->assertSame($refused->json('issue.0.code'), $unmatched->json('issue.0.code'));
        $this->assertSame('not-found', $unmatched->json('issue.0.code'));
        $this->assertSame(2, Patient::withoutGlobalScopes()->count());
        $this->assertSame(1, PartnerObservation::count());
        $this->assertSame($target->id, PartnerObservation::sole()->patient_id);
        foreach (['vital_signs', 'triage_vital_signs', 'patient_recorded_vitals'] as $table) {
            $this->assertSame(0, DB::table($table)->count());
        }

        $route = '/api/mobile/records/partner-readings';
        $this->mobileGetJson($target, $route)->assertOk()->assertJsonPath('meta.total', 1)
            ->assertJsonPath('data.0.id', $id)->assertJsonPath('data.0.code', '8867-4')
            ->assertJsonPath('data.0.value', $observation['valueQuantity']['value'])
            ->assertJsonPath('data.0.sending_system.name', $client->name)
            ->assertJsonPath('data.0.sending_facility.name', $facility->name)
            ->assertJsonPath('data.0.provenance', 'partner_reported');
        $this->mobileGetJson($control, $route)->assertOk()
            ->assertJsonPath('meta.total', 0)->assertJsonCount(0, 'data');

        $this->checkClinicianChart($target, $control, $client, $facility, (string) $observation['valueQuantity']['value']);
    }

    private function documentedObservation(Patient $patient): array
    {
        $guide = file_get_contents(base_path('docs/integrations/OPES_TRIAGE_INTEGRATION.md'));
        if (! preg_match('/```json\R(.*?)\R```/s', $guide, $match)) {
            $this->fail('Expected the pinned integration guide to include its sample FHIR Observation.');
        }

        $observation = json_decode($match[1], true, flags: JSON_THROW_ON_ERROR);
        $this->assertSame('<HEALTH_ID>', $observation['subject']['identifier']['value']);
        $observation['subject']['identifier']['value'] = $patient->health_id;
        return $observation;
    }

    private function checkClinicianChart(
        Patient $target,
        Patient $control,
        IntegrationClient $client,
        Facility $sender,
        string $originalValue
    ): void {
        foreach ([AccountCategoriesSeeder::class, DashboardProfilesSeeder::class, RolesSeeder::class] as $seeder) {
            $this->seed($seeder);
        }
        $receiving = Facility::factory()->create(['type' => 'hospital']);
        $doctorRole = Role::where('name', 'doctor')->sole();
        $doctor = User::factory()->create([
            'primary_facility_id' => $receiving->id,
            'status' => 'active',
            'role_id' => $doctorRole->id,
        ]);
        FacilityRoleAssignment::create([
            'user_id' => $doctor->id,
            'role_id' => $doctorRole->id,
            'facility_id' => $receiving->id,
            'is_active' => true,
            'assigned_at' => now(),
        ]);
        Appointment::create([
            'facility_id' => $receiving->id,
            'provider_id' => $doctor->id,
            'patient_id' => $target->id,
            'appointment_type' => 'consultation',
            'status' => 'scheduled',
            'scheduled_at' => now()->addDay(),
        ]);
        $targetChart = '/facility/patients/'.$target->id.'?tab=partner_reported';
        $this->flushHeaders();
        $this->actingAs($doctor)->withSession(['active_facility_id' => $receiving->id])
            ->get($targetChart)->assertOk()->assertDontSee($client->name);
        ConsentGrant::create([
            'patient_id' => $target->id, 'facility_id' => $receiving->id,
            'status' => 'active', 'scope' => MobileConsentRequestController::SCOPES,
            'authorizing_actor' => 'patient', 'expires_at' => now()->addDay(), 'is_demo' => false,
        ]);
        $this->get($targetChart)->assertOk()
            ->assertSee($client->name)->assertSee($sender->name)->assertSee($originalValue)
            ->assertSee(__('partner_readings.provenance_label'));
        $this->assertDatabaseHas('access_logs', [
            'actor_id' => $doctor->id,
            'patient_id' => $target->id,
            'access_type' => 'read',
            'data_category' => 'partner_reported',
        ]);
        $this->get('/facility/patients/'.$control->id.'?tab=partner_reported')->assertNotFound();
    }
}
