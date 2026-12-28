import java.io.*;
import java.util.*;

public class Main {
    static List<String> itinerary(List<String> tickets) {
        //@ sort
        Map<String, PriorityQueue<String>> flights = new HashMap<>();
        for (String ticket : tickets) {
            String from = ticket.substring(0, 3), to = ticket.substring(4);
            flights.computeIfAbsent(from, f -> new PriorityQueue<>()).add(to);
        }
        Deque<String> path = new ArrayDeque<>(List.of("JFK"));
        LinkedList<String> route = new LinkedList<>();
        //@ look
        while (!path.isEmpty()) {
            PriorityQueue<String> next = flights.get(path.peek());
            //@ fly
            if (next != null && !next.isEmpty()) {
                path.push(next.remove());
            //@ stuck
            } else {
                route.addFirst(path.pop());
            }
        //@ -
        }
        //@ done
        return route;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        List<String> tickets = new ArrayList<>();
        for (int i = 0; i < n; i++) tickets.add(in.readLine().trim());
        System.out.println(String.join(" ", itinerary(tickets)));
    //@ -
    }
}
