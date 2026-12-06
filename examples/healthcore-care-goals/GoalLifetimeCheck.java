import com.opeshealth.healthcore.quickstart.service.CarePlanPathwayService;
import com.opeshealth.healthcore.quickstart.service.CarePlanPathwayService.ClinicalPathwayCode;
import com.opeshealth.healthcore.quickstart.service.CarePlanPathwayService.EnrollCarePlanRequest;
import com.opeshealth.healthcore.quickstart.service.CarePlanPathwayService.LongitudinalCarePlan;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDate;
import java.util.List;
import java.util.UUID;

public class GoalLifetimeCheck {
    private static List<String> identities(LongitudinalCarePlan plan) {
        var ids = new java.util.ArrayList<String>();
        ids.add(plan.carePlanId().toString());
        plan.goals().forEach(goal -> ids.add(goal.goalId().toString()));
        return ids.stream().sorted().toList();
    }

    public static void main(String[] args) throws Exception {
        var patient = UUID.fromString(args[1]);
        var control = UUID.fromString(args[2]);
        var expectedIds = Path.of(args[3]);
        var service = new CarePlanPathwayService();
        if (!service.listPatientCarePlans(control).isEmpty()) {
            throw new AssertionError("Unrelated patient unexpectedly has a plan.");
        }

        if (args[0].equals("enroll")) {
            var plan = service.enrollPatientInPathway(new EnrollCarePlanRequest(UUID.randomUUID(), patient,
                    ClinicalPathwayCode.HEART_FAILURE, "synthetic-operator", LocalDate.of(2020, 1, 1)));
            if (plan.goals().isEmpty() || plan.tasks().isEmpty()) {
                throw new AssertionError("The synthetic plan needs a goal and a task for this check.");
            }
            for (var task : plan.tasks()) {
                service.completeCarePlanTask(plan.carePlanId(), task.taskId(), "synthetic-operator");
            }
            var plans = service.listPatientCarePlans(patient);
            if (plans.size() != 1 || !plans.get(0).goals().equals(plan.goals())
                    || !service.listPatientCarePlans(control).isEmpty()) {
                throw new AssertionError("First-process patient scope or goal preservation failed.");
            }
            Files.write(expectedIds, identities(plan));
            System.out.println("first_process_plans=1 control_plans=0 goal_unchanged_after_tasks=true");
            return;
        }

        if (!args[0].equals("read")) throw new IllegalArgumentException("Unknown test step.");
        var plans = service.listPatientCarePlans(patient);
        boolean same = plans.size() == 1 && identities(plans.get(0)).equals(Files.readAllLines(expectedIds));
        System.out.printf("fresh_process_plans=%d control_plans=0 original_plan_and_goals_retrievable=%s%n",
                plans.size(), same);
        if (!same) System.exit(1);
    }
}
