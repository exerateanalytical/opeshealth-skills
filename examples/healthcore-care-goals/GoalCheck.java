import com.opeshealth.healthcore.quickstart.service.CarePlanPathwayService;
import com.opeshealth.healthcore.quickstart.service.CarePlanPathwayService.CarePlanGoal;
import com.opeshealth.healthcore.quickstart.service.CarePlanPathwayService.ClinicalPathwayCode;
import com.opeshealth.healthcore.quickstart.service.CarePlanPathwayService.EnrollCarePlanRequest;
import com.opeshealth.healthcore.quickstart.service.CarePlanPathwayService.LongitudinalCarePlan;
import java.lang.reflect.Field;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;

public class GoalCheck {
    private static final LocalDate START = LocalDate.of(2025, 1, 2);
    private static final String CLINICIAN = "synthetic-clinician";
    private final CarePlanPathwayService service = new CarePlanPathwayService();
    private final List<String> failures = new ArrayList<>();

    private LongitudinalCarePlan enroll() {
        return service.enrollPatientInPathway(new EnrollCarePlanRequest(
            UUID.randomUUID(), UUID.randomUUID(), ClinicalPathwayCode.DIABETES_T2, CLINICIAN, START));
    }

    private LongitudinalCarePlan read(LongitudinalCarePlan plan) {
        return service.listPatientCarePlans(plan.patientId()).get(0);
    }

    private String goalStatus(LongitudinalCarePlan plan) {
        return read(plan).goals().get(0).achievementStatus();
    }

    private int overdue(LongitudinalCarePlan plan) {
        return service.evaluatePatientCareGaps(plan.patientId(), START.plusYears(1)).overdueCareGapsCount();
    }

    private void completeRemainingTasks(LongitudinalCarePlan plan) {
        for (var task : read(plan).tasks()) {
            if (!task.status().equals("completed")) {
                service.completeCarePlanTask(plan.carePlanId(), task.taskId(), CLINICIAN);
            }
        }
    }

    // The pinned service has no goal-assessment API. Seed only these two controls,
    // then use the same public task-completion and read paths for every patient.
    @SuppressWarnings("unchecked")
    private void seedGoalStatus(LongitudinalCarePlan plan, String status) throws ReflectiveOperationException {
        Field records = CarePlanPathwayService.class.getDeclaredField("carePlansById");
        records.setAccessible(true);
        Object storedPlan = ((Map<UUID, ?>) records.get(service)).get(plan.carePlanId());
        Field goalList = storedPlan.getClass().getDeclaredField("goals");
        goalList.setAccessible(true);
        var goals = (List<CarePlanGoal>) goalList.get(storedPlan);
        var goal = goals.get(0);
        goals.set(0, new CarePlanGoal(goal.goalId(), goal.description(), goal.loincCode(),
            goal.targetMeasureText(), status, goal.targetDate()));
    }

    private void check(String name, String expected, String actual) {
        boolean okay = expected.equals(actual);
        if (!okay) {
            failures.add(name);
        }
        System.out.printf("%s %s | expected=%s actual=%s%n", okay ? "PASS" : "FAIL", name, expected, actual);
    }

    private void run() throws ReflectiveOperationException {
        var unassessed = enroll();
        var unmet = enroll();
        var met = enroll();
        var unrelated = enroll();
        seedGoalStatus(unmet, "not-achieved");
        seedGoalStatus(met, "achieved");
        int before = overdue(unassessed);
        service.completeCarePlanTask(unassessed.carePlanId(), unassessed.tasks().get(0).taskId(), CLINICIAN);
        check("partial", "in-progress", goalStatus(unassessed));
        completeRemainingTasks(unassessed);
        completeRemainingTasks(unmet);
        completeRemainingTasks(met);
        check("unassessed", "in-progress", goalStatus(unassessed));
        check("unmet", "not-achieved", goalStatus(unmet));
        check("met", "achieved", goalStatus(met));
        var completed = read(unassessed).tasks().stream().allMatch(task -> task.status().equals("completed"));
        check("task-records", "true", Boolean.toString(completed));
        check("unrelated-patient", "in-progress", goalStatus(unrelated));
        int after = overdue(unassessed);
        System.out.printf("Overdue tasks before=%d after=%d; observations submitted=0%n", before, after);
        if (before != 2 || after != 0) {
            throw new AssertionError("The overdue-task control failed");
        }
    }

    public static void main(String[] args) throws ReflectiveOperationException {
        if (args.length != 1 || !(args[0].equals("baseline") || args[0].equals("candidate"))) {
            throw new IllegalArgumentException("Expected baseline or candidate");
        }
        var probe = new GoalCheck();
        probe.run();
        var expected = args[0].equals("baseline") ? List.of("unassessed", "unmet") : List.of();
        if (!probe.failures.equals(expected)) {
            throw new AssertionError("Unexpected failure set: " + probe.failures);
        }
        System.out.printf("%s: %d/6 clinical expectations passed; expected failure set confirmed.%n",
            args[0], 6 - probe.failures.size());
    }
}
